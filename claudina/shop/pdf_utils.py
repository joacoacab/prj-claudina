"""
Utilidades para generar PDFs de pedidos.
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from django.conf import settings


def generate_order_pdf(order):
    """
    Genera un PDF profesional con los detalles de un pedido.
    
    Args:
        order: Instancia del modelo Order
        
    Returns:
        BytesIO: Buffer con el contenido del PDF
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # ============================================
    # ESTILOS PERSONALIZADOS
    # ============================================
    
    # Título principal
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=28,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=10,
        spaceBefore=0,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    
    # Subtítulo
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#333333'),
        spaceAfter=20,
        spaceBefore=0,
        alignment=TA_CENTER,
        fontName='Helvetica',
    )
    
    # Encabezados de sección
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=12,
        spaceBefore=20,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold',
        borderWidth=0,
        borderPadding=0,
    )
    
    # Texto normal
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#333333'),
        spaceAfter=6,
        alignment=TA_LEFT,
        fontName='Helvetica',
    )
    
    # Texto pequeño
    small_style = ParagraphStyle(
        'SmallStyle',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        spaceAfter=4,
        alignment=TA_LEFT,
        fontName='Helvetica',
    )
    
    # ============================================
    # ENCABEZADO
    # ============================================
    
    title = Paragraph("CLAUDINA", title_style)
    elements.append(title)
    
    subtitle = Paragraph("Tienda Mayorista", subtitle_style)
    elements.append(subtitle)
    
    comprobante = Paragraph("COMPROBANTE DE PEDIDO", section_style)
    comprobante.alignment = TA_CENTER
    elements.append(comprobante)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # ============================================
    # INFORMACIÓN DEL PEDIDO
    # ============================================
    
    order_data = [
        ['<b>Número de Pedido:</b>', f'<b>#{order.id}</b>'],
        ['<b>Fecha:</b>', order.created_at.strftime("%d/%m/%Y %H:%M")],
        ['<b>Estado:</b>', '<b>Confirmado</b>'],
    ]
    
    order_table = Table(order_data, colWidths=[4*cm, 12*cm])
    order_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(order_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # ============================================
    # DATOS DEL CLIENTE
    # ============================================
    
    section_title = Paragraph("<b>DATOS DEL CLIENTE</b>", section_style)
    elements.append(section_title)
    
    client_data = [
        ['<b>Nombre:</b>', order.customer_name],
        ['<b>Email:</b>', order.customer_email],
        ['<b>Teléfono:</b>', order.customer_phone],
        ['<b>Dirección:</b>', order.customer_address],
    ]
    
    if order.notes:
        client_data.append(['<b>Notas:</b>', order.notes])
    
    client_table = Table(client_data, colWidths=[4*cm, 12*cm])
    client_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a1a')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(client_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # ============================================
    # ITEMS DEL PEDIDO
    # ============================================
    
    section_title = Paragraph("<b>ITEMS DEL PEDIDO</b>", section_style)
    elements.append(section_title)
    
    # Encabezados de la tabla
    items_data = [
        ['<b>Producto</b>', '<b>Cantidad</b>', '<b>Precio Unit.</b>', '<b>Total</b>']
    ]
    
    # Agregar items
    for item in order.orderitem_set.all():
        # Formatear precios con punto como separador de miles y coma para decimales (formato argentino)
        unit_price_str = f"${item.unit_price:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        line_total_str = f"${item.line_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        
        items_data.append([
            item.product.name,
            str(item.quantity),
            unit_price_str,
            line_total_str
        ])
    
    # Fila de total
    total_str = f"${order.total_amount:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    items_data.append([
        '<b>TOTAL</b>',
        '',
        '',
        f'<b>{total_str}</b>'
    ])
    
    items_table = Table(items_data, colWidths=[8*cm, 2.5*cm, 3*cm, 2.5*cm])
    items_table.setStyle(TableStyle([
        # Encabezado
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007bff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (-1, 0), 'RIGHT'),
        
        # Filas de datos
        ('TEXTCOLOR', (0, 1), (-1, -2), colors.HexColor('#1a1a1a')),
        ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -2), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -2), 8),
        ('TOPPADDING', (0, 1), (-1, -2), 8),
        ('ALIGN', (0, 1), (0, -2), 'LEFT'),
        ('ALIGN', (1, 1), (1, -2), 'CENTER'),
        ('ALIGN', (2, 1), (-1, -2), 'RIGHT'),
        
        # Fila de total
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f8f9fa')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#1a1a1a')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
        ('TOPPADDING', (0, -1), (-1, -1), 10),
        ('ALIGN', (0, -1), (0, -1), 'LEFT'),
        ('ALIGN', (1, -1), (1, -1), 'CENTER'),
        ('ALIGN', (2, -1), (-1, -1), 'RIGHT'),
        
        # Bordes
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Padding
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 0.5*inch))
    
    # ============================================
    # PIE DE PÁGINA
    # ============================================
    
    footer_text = Paragraph(
        "Gracias por tu compra. Te contactaremos pronto para coordinar la entrega.",
        normal_style
    )
    footer_text.alignment = TA_CENTER
    elements.append(footer_text)
    elements.append(Spacer(1, 0.2*inch))
    
    footer_company = Paragraph(
        "Claudina - Tienda Mayorista<br/>© 2024",
        small_style
    )
    footer_company.alignment = TA_CENTER
    elements.append(footer_company)
    
    # ============================================
    # CONSTRUIR PDF
    # ============================================
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
