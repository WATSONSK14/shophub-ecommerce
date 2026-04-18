from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from app.forms import RegisterForm, LoginForm, ResendEmailForm, ForgotPassword, ResetPassword, ForgotUsername
from app.extensions import db, limiter
from app.models import User, Token
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, current_user
from app.services.token_service import generate_verification_token, confirm_verification_token, PASSWORD_RESET_SALT, EMAIL_VERIFICATION_SALT, USERNAME_SEND_SALT
from app.services.mail_service import verification_url, send_mail
from datetime import datetime, timedelta


auth_bp = Blueprint("auth", __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("3 per 5 minutes", methods=["POST"], error_message="Too many registration attempts. Please wait 5 minutes.")
def register():
    form = RegisterForm()
    if current_user.is_authenticated:
        flash("Please log out to create a new account!", "warning")
        return redirect(url_for('main.home'))

    if form.validate_on_submit():
        username = form.username.data
        email = form.email.data
        password = form.password.data

        username_check = db.session.execute(db.select(User).filter_by(username=username)).scalar_one_or_none()
        email_check = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()

        if username_check:
            flash("Username already registered", "warning")
            return render_template("auth/register.html", form=form)
        
        if email_check:
            flash("Email already registered", "warning")
            return render_template("auth/register.html", form=form)

        hashed_password = generate_password_hash(password)

        # Send Mail
        token = generate_verification_token(email, EMAIL_VERIFICATION_SALT)
        vf_url = verification_url(token=token, route="auth.verify_email")

        send_mail(user_email=email, subject="Email Verification",
                   body=f"Please click here to verify your email address. {vf_url}")
        send_mail_time = datetime.utcnow()

        try:
            new_user = User(
                username=username,
                email=email,
                password=hashed_password,
                last_email_send=send_mail_time,
            )
            db.session.add(new_user)
            db.session.flush()

            verify_token = Token(
                token=token,
                user_id=new_user.id,
                reason="register",
            )

            db.session.add(verify_token)
            db.session.commit()
            current_app.logger.info(f"New user registered: {username} ({email})")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Registration DB error for {username}: {str(e)}")
            flash("Something went wrong. Please try again.", "danger")
            return render_template("auth/register.html", form=form)
        
        return render_template("auth/email/email_verified_wait.html", email=email)
    return render_template("auth/register.html", form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute", methods=["POST"], error_message="You have made too many login attempts. Please try again in 1 minute.")
def login():
    
    if current_user.is_authenticated:
        flash("You are already logged in!", "warning")
        return redirect(url_for("main.home"))

    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = db.session.execute(db.select(User).filter_by(username=username)).scalar_one_or_none()

        if not user:
            current_app.logger.warning(f"Failed login attempt: Username '{username}' not found.")
            flash("No such user found. Please check your credentials.", "danger")
            return render_template("auth/login.html", form=form)
        
        if not check_password_hash(user.password, password):
            current_app.logger.warning(f"Failed login attempt: Invalid password for user '{username}'.")
            flash("Invalid username or password. Please check your credentials and try again!", "danger")
            return render_template("auth/login.html", form=form)
        
        if user.is_verified:
            login_user(user)
            current_app.logger.info(f"User logged in: {username}")
            flash("Login successful! Redirecting to the homepage.", "success")
            return redirect(url_for('main.home'))
        else:
            flash("You must verify your email address before logging in!", "danger")
            return redirect(url_for('auth.login'))
    
    return render_template("auth/login.html", form=form)



@auth_bp.route('/logout', methods=['POST'])
def logout():
    if current_user.is_authenticated:
        username = current_user.username
        logout_user()
        current_app.logger.info(f"User logged out: {username}")
        flash("Logout Successful!", "success")
    return redirect(url_for('main.home'))

@auth_bp.route("/verify/<token>")
def verify_email(token):
    email = confirm_verification_token(token, EMAIL_VERIFICATION_SALT, expiration=3600)
    if email is None:
        flash("The verification link is invalid or expired.", "danger")
        return redirect(url_for("auth.login"))
    
    user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
    token_check = db.session.execute(db.select(Token).filter_by(token=token)).scalar_one_or_none()

    if token_check and not token_check.is_active:
        flash("Your verification token has expired. Please request a new code and try again.", "danger")
        return redirect(url_for('auth.resend_verification'))

    if user:
        if user.is_verified:
            flash("This account has already been verified.", "warning")
            return render_template("auth/email/email_verified.html")
        else:
            user.is_verified = True
            token_check.is_active = False
            db.session.commit()
            current_app.logger.info(f"Email verified for user: {user.username}")
    return render_template("auth/email/email_verified.html")

@auth_bp.route('/resend-verification', methods=['GET', 'POST'])
@limiter.limit("2 per 5 minutes", methods=["POST"], error_message="You have made too many verification requests. Please try again in 5 minutes.")
def resend_verification():

    form = ResendEmailForm()
    if form.validate_on_submit():
        email = form.email.data
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()

        if not user:
            flash("User not found.", "danger")
            return render_template("auth/email/resend_verification.html", form=form)

        if user.is_verified:
            flash("This account has already been verified. You may now log in.", "warning")
            return redirect(url_for('auth.login'))
        
        now = datetime.utcnow()

        if user.last_email_send is None or now - user.last_email_send >= timedelta(minutes=5):
            token = generate_verification_token(email, EMAIL_VERIFICATION_SALT)
            vf_url = verification_url(token=token, route="auth.verify_email")

            send_mail(user_email=email, subject="Email Verification",
                    body=f"Please click here to verify your email address. {vf_url}")

            verify_token = Token(
                token=token,
                user_id=user.id,
                reason="resend-verification",
            )
            db.session.add(verify_token)

            user.last_email_send = now
            db.session.commit()

            flash("We have resent your verification code. Please check your email inbox.", "success")
            return render_template("auth/email/email_verified_wait.html", email=email,)

        else:
            time_diff = now - user.last_email_send
            minutes = int(time_diff.total_seconds() // 60)
            left_time = 5 - minutes

            flash(f"You can request a new verification code again after {left_time} minutes.", "warning")
            return render_template("auth/email/resend_verification.html", form=form)


    return render_template("auth/email/resend_verification.html", form=form)


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
@limiter.limit("5 per 5 minutes", methods=["POST"], error_message="You have requested too many resets. Please try again in 5 minutes.")
def forgot_password():
    form = ForgotPassword()
    if form.validate_on_submit():
        email = form.email.data
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()

        if not user:
            flash("No such user exists. Please try again.", "danger")
            return render_template("auth/password/forgot_password.html", form=form)
        
        now = datetime.utcnow()
        
        if not user.is_verified:
            flash("The user has not been verified. Please complete verification to proceed.", "warning")
            return redirect(url_for('auth.resend_verification'))

        if user.last_email_send is None or now - user.last_email_send >= timedelta(minutes=5):
            token = generate_verification_token(email, PASSWORD_RESET_SALT)
            vf_url = verification_url(token=token, route="auth.reset_password")

            send_mail(email, subject="Reset Password", body=f"Please click here to reset your password.{vf_url}")

            user.last_email_send = now

            verify_token = Token(
            token=token,
            user_id=user.id,
            reason="forgot-password",
            )
            db.session.add(verify_token)
            db.session.commit()

            flash("The password reset link has been sent to your email address.", "success")
            return render_template("auth/password/password_reset_wait.html", email=email)
        
        else:
            time_diff = now - user.last_email_send
            minutes = int(time_diff.total_seconds() // 60)
            left_time = 5 - minutes

            flash(f"You can request a new verification code again after {left_time} minutes.", "warning")
            return render_template("auth/email/resend_verification.html", form=form)
        
    return render_template("auth/password/forgot_password.html", form=form)



@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
@limiter.limit("2 per 5 minutes", methods=["POST"], error_message="You have requested too many resets. Please try again in 5 minutes.")
def reset_password(token):
    form = ResetPassword()

    email = confirm_verification_token(token, PASSWORD_RESET_SALT, expiration=1800)
    if email is None:
        flash("The reset link is invalid or expired.", "danger")
        return redirect(url_for("main.home"))

    user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
    token_check = db.session.execute(db.select(Token).filter_by(token=token)).scalar_one_or_none()

    if token_check and not token_check.is_active:
        flash("Your verification token has expired. Please request a new code and try again.", "danger")
        return redirect(url_for('auth.resend_verification'))

    if user:
        if form.validate_on_submit():
            password = form.password.data
            password_hashed = generate_password_hash(password)
            user.password = password_hashed
            token_check.is_active=False
            db.session.commit()

            flash("Password reset successful. Redirecting...", "success")
            return redirect(url_for('auth.login'))
        
    return render_template("auth/password/password_reset.html", form=form, token=token)
    

@auth_bp.route('/forgot-username', methods=['GET', 'POST'])
@limiter.limit("6 per 5 minutes", methods=["POST"], error_message="You have made too many requests to learn username. Please try again in 5 minutes.")
def forgot_username():
    form = ForgotUsername()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()

        if not user:
            flash("No such user exists. Please try again.", "danger")
            return render_template("auth/username/forgot_username.html", form=form)
        
        if not check_password_hash(user.password, password):
            flash("Invalid username or password. Please check your credentials and try again!", "danger")
            return render_template("auth/username/forgot_username.html", form=form)
        
        if not user.is_verified:
            flash("The user has not been verified. Please complete verification to proceed.", "warning")
            return redirect(url_for('auth.resend_verification'))

        now = datetime.utcnow()

        if user.last_email_send is None or now - user.last_email_send >= timedelta(minutes=5):
            token = generate_verification_token(email=email, salt=USERNAME_SEND_SALT)
            vf_url = verification_url(token=token, route="auth.send_username")

            send_mail(email, subject="Send Username", body=f"Click the verification link to learn your username. {vf_url}")

            user.last_email_send = now

            verify_token = Token(
            token=token,
            user_id=user.id,
            reason="forgot-username",
            )
            db.session.add(verify_token)
            db.session.commit()

            flash("Your Username Has Been Sent to Your Email Address.", "success")
            return render_template("auth/username/send_username_wait.html", email=email)
        
        else:
            time_diff = now - user.last_email_send
            minutes = int(time_diff.total_seconds() // 60)
            left_time = 5 - minutes

            flash(f"You can request a new verification code again after {left_time} minutes.", "warning")
            return render_template("auth/email/resend_verification.html", form=form)

    return render_template("auth/username/forgot_username.html", form=form)



@auth_bp.route('/send-username/<token>', methods=['GET', 'POST'])
@limiter.limit("2 per 5 minutes", methods=["POST"], error_message="You have made too many requests to learn username. Please try again in 5 minutes.")
def send_username(token):
    email = confirm_verification_token(token=token, salt=USERNAME_SEND_SALT, expiration=1800)

    if email is None:
        flash("The reset link is invalid or expired.", "danger")
        return redirect(url_for("main.home"))
    
    user = db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none()
    token_check = db.session.execute(db.select(Token).filter_by(token=token)).scalar_one_or_none()

    if token_check and not token_check.is_active:
        flash("Your verification token has expired. Please request a new code and try again.", "danger")
        return redirect(url_for('auth.resend_verification'))

    if user:
        username = user.username
        send_mail(email, subject="Username", body=f"Your Username {username}")
        token_check.is_active=False
        db.session.commit()

        flash("Your Username Has Been Sent to Your Email Address.", "success")
        return redirect(url_for('auth.login'))
    
    return render_template("auth/username/send_username_wait.html", email=email)