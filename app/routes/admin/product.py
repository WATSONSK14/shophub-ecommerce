from flask import Blueprint, redirect, render_template, url_for, flash, request, current_app
from app.utils import admin_required
from app.extensions import db
from app.models import Product, Category
from app.forms import AdminProductForm
from slugify import slugify
from app.services import save_image, delete_image

admin_product_bp = Blueprint("admin_product", __name__, url_prefix="/admin/product")


@admin_product_bp.route('/')
@admin_required
def products():
    all_products = db.session.execute(db.select(Product)).scalars().all()
    form = AdminProductForm()
    return render_template("admin/product/all_products.html", all_products=all_products, form=form)


@admin_product_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    form = AdminProductForm()
    categories = db.session.execute(db.select(Category)).scalars().all()

    form.category_id.choices = [
        (category.id, category.name) for category in categories
    ]
    
    if form.validate_on_submit():
        name = form.name.data
        description = form.description.data
        price = form.price.data
        stock = form.stock.data
        image = form.image.data
        slug = slugify(name)
        image_url = save_image(image) if image else None

        product_check = db.session.execute(db.select(Product).filter_by(name=name)).scalar_one_or_none()

        if product_check:
            flash("This product is already available!","warning")
            return render_template("admin/product/add_product.html", form=form)
        
        new_product=Product(
            name=name,
            slug=slug,
            description=description,
            price=price,
            stock=stock,
            image_url=image_url,
            category_id=form.category_id.data,
        )
        db.session.add(new_product)
        db.session.commit()
        current_app.logger.info(f"Admin {request.remote_addr} added product: {name} (ID: {new_product.id})")

        flash("Product added successfully.", "success")
        return redirect(url_for('admin_product.products'))
    
    return render_template("admin/product/add_product.html",form=form)


@admin_product_bp.route('/update/<int:id>',methods=['GET', 'POST'])
@admin_required
def update_product(id):
    form = AdminProductForm()
    product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()
    categories = db.session.execute(db.select(Category)).scalars().all()
    form.category_id.choices = [(category.id, category.name) for category in categories]

    if not product:
        flash("This product is not registered.", "danger")
        return redirect(url_for('admin_product.products'))
    
    if request.method == "GET":
        form.name.data = product.name
        form.description.data = product.description
        form.price.data = product.price
        form.stock.data = product.stock
        form.category_id.data = product.category_id
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.category_id = form.category_id.data
        product.slug = slugify(form.name.data)

        if form.image.data:
            image_url = save_image(form.image.data)
            product.image_url = image_url

        db.session.commit()
        current_app.logger.info(f"Admin {request.remote_addr} updated product: {product.name} (ID: {product.id})")
        
        flash("Product updated successfully.", "success")
        return redirect(url_for('admin_product.products'))
    
    return render_template("admin/product/update_product.html", form=form, product=product)


@admin_product_bp.route('/delete/<int:id>', methods=['POST'])
@admin_required
def delete_product(id):
    product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()
    
    if not product:
        flash("No such product found...", "danger")
        return redirect(url_for('admin_product.products'))
    
    if product.image_url:
        delete_image(product.image_url)

    db.session.delete(product)
    db.session.commit()
    current_app.logger.info(f"Admin {request.remote_addr} deleted product: {product.name} (ID: {id})")

    

    flash("Product deleted successfully.","success")
    return redirect(url_for('admin_product.products'))


@admin_product_bp.route('/detail/<int:id>')
@admin_required
def product_detail(id):
    product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()

    if not product:
        flash("No such product found...", "warning")
        return redirect(url_for('admin_product.products'))
    
    form = AdminProductForm()
    return render_template("admin/product/product_detail.html", product=product, form=form)


@admin_product_bp.route('/toggle/<int:id>', methods=['POST'])
@admin_required
def active_product(id):
    product = db.session.execute(db.select(Product).filter_by(id=id)).scalar_one_or_none()

    if not product:
        flash("No such product found...", "danger")
        return redirect(url_for('admin_product.products'))
    

    product.is_active = not product.is_active
    
    db.session.commit()
    flash(f"The product is now {'active' if product.is_active else 'inactive'}.",
          "success" if product.is_active else "warning")

    return redirect(url_for("admin_product.products"))
