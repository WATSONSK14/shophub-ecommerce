import pytest
from unittest.mock import patch


def test_delete_image_no_url():
    from app.services.file_service import delete_image

    delete_image(None)


def test_delete_image_file_exists():
    from app.services.file_service import delete_image

    with patch("app.services.file_service.os.path.exists", return_value=True), \
         patch("app.services.file_service.os.remove") as mock_remove:

        delete_image("uploads/test.png")

        mock_remove.assert_called_once()



def test_delete_image_oserror(app):
    from app.services.file_service import delete_image

    with app.app_context():
        with patch("app.services.file_service.os.path.exists", return_value=True), \
             patch("app.services.file_service.os.remove", side_effect=OSError("fail")), \
             patch("app.services.file_service.current_app.logger.warning") as mock_warn:

            delete_image("uploads/test.png")

            mock_warn.assert_called_once()