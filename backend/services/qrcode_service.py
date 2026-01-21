import qrcode
from pathlib import Path
from backend.utils.network import get_server_url
from backend.config import Config


def generate_table_qrcode(table_number: int, frontend_port: int = 5173) -> str:
    """
    Generate QR code for a table that links to the customer ordering page.

    Args:
        table_number: The table number to generate QR code for
        frontend_port: The frontend development server port

    Returns:
        Path to the generated QR code image
    """
    # Create QR code directory if it doesn't exist
    qr_folder = Config.QRCODE_FOLDER
    qr_folder.mkdir(parents=True, exist_ok=True)

    # Get the server URL (local network IP)
    server_url = get_server_url(frontend_port)

    # Customer ordering URL
    order_url = f'{server_url}/customer/menu?table={table_number}'

    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(order_url)
    qr.make(fit=True)

    # Create image
    img = qr.make_image(fill_color='black', back_color='white')

    # Save image
    filename = f'table_{table_number}.png'
    filepath = qr_folder / filename
    img.save(filepath)

    return str(filepath)


def get_qrcode_path(table_number: int) -> str:
    """Get the path to a table's QR code image"""
    return str(Config.QRCODE_FOLDER / f'table_{table_number}.png')


def qrcode_exists(table_number: int) -> bool:
    """Check if a QR code exists for a table"""
    path = Path(get_qrcode_path(table_number))
    return path.exists()
