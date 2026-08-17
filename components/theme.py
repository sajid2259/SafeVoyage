"""Visual theme for Smart Tour BD.

Centralises the colour palette, fonts and ttk style configuration so every
screen in the application looks consistent. Keeping this in one place also
means the whole look-and-feel can be tweaked from a single file.
"""
import tkinter as tk
from tkinter import ttk

# ---------------------------------------------------------------------------
# Palette - warm sunset / ocean tones to read as "travel & tourism"
# ---------------------------------------------------------------------------
TEAL_DARK = '#0B5A55'
TEAL = '#0F766E'
SKY = '#0EA5E9'
SKY_LIGHT = '#BAE6FD'
SUNSET = '#F97316'
SUNSET_DARK = '#C2410C'
GOLD = '#FACC15'
SUCCESS = '#16A34A'
DANGER = '#DC2626'
DANGER_DARK = '#991B1B'

BG = '#F1F5F9'
BG_ALT = '#E2E8F0'
CARD_BG = '#FFFFFF'
IMMERSIVE_CARD_BG = '#FFFFFF'
IMMERSIVE_BACKDROP = '#F8FAFC'
IMMERSIVE_BORDER = '#CBD5E1'
TEXT = '#0F172A'
TEXT_MUTED = '#64748B'
BORDER = '#E2E8F0'

# Page-specific accent palettes for immersive screens
PAGE_THEMES = {
    'bus': {
        'heading': '#1E40AF',
        'heading_active': '#1E3A8A',
        'accent': '#F97316',
        'backdrop': '#F0F9FF',
        'border': '#93C5FD',
    },
    'bookings': {
        'heading': '#047857',
        'heading_active': '#065F46',
        'accent': '#FACC15',
        'backdrop': '#F0FDF4',
        'border': '#86EFAC',
    },
    'create_booking': {
        'heading': '#6D28D9',
        'heading_active': '#5B21B6',
        'accent': '#F97316',
        'backdrop': '#FAF5FF',
        'border': '#C4B5FD',
    },
}

FONT_FAMILY = 'Segoe UI'


def font(size, weight='normal'):
    return (FONT_FAMILY, size, weight)


def setup_style(root: tk.Tk) -> ttk.Style:
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass

    root.configure(bg=BG)

    style.configure('.', font=font(10), background=BG, foreground=TEXT)

    # ---- Text styles ----
    style.configure('App.TFrame', background=BG)
    style.configure('Card.TFrame', background=CARD_BG)
    style.configure('Sidebar.TFrame', background=TEAL_DARK)
    style.configure('Topbar.TFrame', background=CARD_BG)

    style.configure('HeroTitle.TLabel', font=font(24, 'bold'), background=BG, foreground=TEXT)
    style.configure('Title.TLabel', font=font(20, 'bold'), background=BG, foreground=TEXT)
    style.configure('Subtitle.TLabel', font=font(11), background=BG, foreground=TEXT_MUTED)
    style.configure('CardTitle.TLabel', font=font(13, 'bold'), background=CARD_BG, foreground=TEXT)
    style.configure('CardBody.TLabel', font=font(10), background=CARD_BG, foreground=TEXT_MUTED)
    style.configure('CardBig.TLabel', font=font(26, 'bold'), background=CARD_BG, foreground=TEAL)
    style.configure('SectionHeader.TLabel', font=font(15, 'bold'), background=BG, foreground=TEXT)
    style.configure('Muted.TLabel', font=font(9), background=BG, foreground=TEXT_MUTED)
    style.configure('MutedCard.TLabel', font=font(9), background=CARD_BG, foreground=TEXT_MUTED)
    style.configure('Price.TLabel', font=font(14, 'bold'), background=CARD_BG, foreground=SUNSET_DARK)
    style.configure('Status.TLabel', font=font(9, 'bold'), background=CARD_BG, foreground=SUCCESS)

    style.configure('SidebarBrand.TLabel', font=font(16, 'bold'), background=TEAL_DARK, foreground='white')
    style.configure('SidebarSub.TLabel', font=font(9), background=TEAL_DARK, foreground=SKY_LIGHT)
    style.configure('SidebarUser.TLabel', font=font(10, 'bold'), background=TEAL_DARK, foreground='white')
    style.configure('SidebarRole.TLabel', font=font(9), background=TEAL_DARK, foreground=SKY_LIGHT)

    # ---- Buttons ----
    style.configure('Accent.TButton', font=font(10, 'bold'), padding=(14, 9),
                     background=SUNSET, foreground='white', borderwidth=0)
    style.map('Accent.TButton',
              background=[('active', SUNSET_DARK), ('disabled', BG_ALT)],
              foreground=[('disabled', TEXT_MUTED)])

    style.configure('Primary.TButton', font=font(10, 'bold'), padding=(14, 9),
                     background=TEAL, foreground='white', borderwidth=0)
    style.map('Primary.TButton', background=[('active', TEAL_DARK)])

    style.configure('Secondary.TButton', font=font(9, 'bold'), padding=(10, 6),
                     background=BG_ALT, foreground=TEXT, borderwidth=0)
    style.map('Secondary.TButton', background=[('active', '#CBD5E1')])

    style.configure('Danger.TButton', font=font(9, 'bold'), padding=(10, 6),
                     background='#FEE2E2', foreground=DANGER_DARK, borderwidth=0)
    style.map('Danger.TButton', background=[('active', '#FCA5A5')])

    style.configure('Sidebar.TButton', font=font(10), padding=(12, 10),
                     background=TEAL_DARK, foreground='white', borderwidth=0, anchor='w')
    style.map('Sidebar.TButton', background=[('active', TEAL)])

    style.configure('SidebarActive.TButton', font=font(10, 'bold'), padding=(12, 10),
                     background=SUNSET, foreground='white', borderwidth=0, anchor='w')
    style.map('SidebarActive.TButton', background=[('active', SUNSET_DARK)])

    # ---- Inputs ----
    style.configure('TEntry', padding=6, fieldbackground='white')
    style.configure('TCombobox', padding=6)
    style.configure('TSpinbox', padding=6)

    # ---- Notebook / Treeview ----
    style.configure('Treeview', font=font(10), rowheight=28, background='white',
                     fieldbackground='white', foreground=TEXT)
    style.configure('Treeview.Heading', font=font(10, 'bold'), background=TEAL,
                     foreground='white', relief='flat', padding=(8, 6))
    style.map('Treeview.Heading', background=[('active', TEAL_DARK)])
    style.map('Treeview', background=[('selected', SKY_LIGHT)], foreground=[('selected', TEXT)])

    for key, palette in PAGE_THEMES.items():
        style_name = {
            'bus': 'Bus',
            'bookings': 'Bookings',
            'create_booking': 'CreateBooking',
        }[key] + '.Treeview.Heading'
        style.configure(style_name, font=font(10, 'bold'), background=palette['heading'],
                         foreground='white', relief='flat', padding=(8, 6))
        style.map(style_name, background=[('active', palette['heading_active'])])

    style.configure('Card.TLabelframe', background=CARD_BG, borderwidth=1, relief='solid')
    style.configure('Card.TLabelframe.Label', background=CARD_BG, foreground=TEAL_DARK, font=font(10, 'bold'))

    return style


def make_badge(parent, text, bg, fg='white'):
    """Small rounded-looking status/label chip built from a plain tk.Label."""
    lbl = tk.Label(parent, text=text, bg=bg, fg=fg, font=font(9, 'bold'),
                    padx=10, pady=3)
    return lbl
