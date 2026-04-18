from flask import Blueprint, redirect, render_template, url_for, flash, request, current_app
from app.utils import admin_required
from app.extensions import db
from app.forms import AdminCategoryForm
from app.models import Category
from slugify import slugify
from app.services import save_image, delete_image

admin_category_bp = Blueprint("admin_category", __name__, url_prefix="/admin/category")



@admin_category_bp.route('/')
@admin_required
def categories():
    all_categories = db.session.execute(db.select(Category)).scalars().all()
    form = AdminCategoryForm()
    return render_template("admin/category/all_category.html", all_categories=all_categories, form=form)


@admin_category_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add_category():
    form = AdminCategoryForm()
    if form.validate_on_submit():
        name = form.name.data
        description = form.description.data
        slug = slugify(name)
        image = form.image.data
        image_url = save_image(image) if image else None

        category = db.session.execute(db.select(Category).filter_by(name=name)).scalar_one_or_none()

        if category:
            flash("This category already exists!", "danger")
            return render_template("admin/category/add_category.html", form=form)
        
        new_category=Category(
            name=name,
            slug=slug,
            description=description,
            image_url=image_url
        )
        db.session.add(new_category)
        db.session.commit()
        current_app.logger.info(f"Admin {request.remote_addr} added category: {name} (ID: {new_category.id})")
        return redirect(url_for('admin_category.categories'))
    return render_template("admin/category/add_category.html", form=form)


@admin_category_bp.route('/delete/<int:id>', methods=['POST'])
@admin_required
def delete_category(id):
    category = db.session.execute(db.select(Category).filter_by(id=id)).scalar_one_or_none()
    if not category:
        flash("Such a category does not exist.", "danger")
        return redirect(url_for('admin_category.categories'))
    
    if category.image_url:
        delete_image(category.image_url)
    
    db.session.delete(category)
    db.session.commit()
    current_app.logger.info(f"Admin {request.remote_addr} deleted category: {category.name} (ID: {id})")

    flash("Category Successfully Deleted", "success")
    return redirect(url_for('admin_category.categories'))


@admin_category_bp.route('/update/<int:id>', methods=['GET', 'POST'])
@admin_required
def update_category(id):
    form = AdminCategoryForm()
    category = db.session.execute(db.select(Category).filter_by(id=id)).scalar_one_or_none()

    if not category:
        flash("Such a category does not exist.", "danger")
        return redirect(url_for('admin_category.categories'))
    
    if request.method == "GET":
        form.name.data = category.name
        form.description.data = category.description


    if form.validate_on_submit():
        name = form.name.data
        description = form.description.data
        slug = slugify(name)
        
        category.name = name
        category.description = description
        category.slug = slug

        if form.image.data:
            image_url = save_image(form.image.data)
            category.image_url = image_url
        
        db.session.commit()
        current_app.logger.info(f"Admin {request.remote_addr} updated category: {category.name} (ID: {category.id})")

        flash("Category Updated", "success")
        return redirect(url_for('admin_category.categories'))

    return render_template("admin/category/update_category.html", form=form, category=category)


@admin_category_bp.route('/<int:id>')
@admin_required
def category_detail(id):
    category = db.session.execute(db.select(Category).filter_by(id=id)).scalar_one_or_none()

    if not category:
        flash("Such a category does not exist.", "danger")
        return redirect(url_for('admin_category.categories'))
    
    form = AdminCategoryForm()
    return render_template("admin/category/category_detail.html", category=category, form=form)