"""Reusable, pre-themed UI building blocks used across every screen.

Keeping these in one place is what makes the app look consistent page to
page: every card, stat tile and page header is built the same way instead
of each screen inventing its own paddings and colours.
"""
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

from . import theme
from .banners import get_banner


def card(parent, padding=16, immersive=False, page_theme=None):
    """A bordered white 'card' panel. Add widgets with Card*/MutedCard styles
    directly inside so backgrounds line up."""
    palette = theme.PAGE_THEMES.get(page_theme, {}) if page_theme else {}
    card_border = palette.get('border', theme.IMMERSIVE_BORDER) if immersive else theme.BORDER
    card_bg = theme.IMMERSIVE_CARD_BG if immersive else theme.CARD_BG
    thickness = 2 if immersive else 1
    outer = tk.Frame(parent, bg=card_bg, highlightbackground=card_border,
                      highlightthickness=thickness, bd=0)
    inner = ttk.Frame(outer, style='Card.TFrame', padding=padding)
    inner.pack(fill='both', expand=True)
    outer.inner = inner
    return outer


def stat_card(parent, icon, label, value, accent=None):
    accent = accent or theme.TEAL
    outer = card(parent, padding=16)
    body = outer.inner
    top = ttk.Frame(body, style='Card.TFrame')
    top.pack(fill='x')
    tk.Label(top, text=icon, font=(theme.FONT_FAMILY, 20), bg=theme.CARD_BG, fg=accent).pack(side='left')
    ttk.Label(body, text=str(value), style='CardBig.TLabel').pack(anchor='w', pady=(6, 0))
    ttk.Label(body, text=label, style='CardBody.TLabel').pack(anchor='w')
    return outer


def _photo(name, w, h, title=None, subtitle=None):
    path = get_banner(name, w, h, title=title, subtitle=subtitle)
    img = Image.open(path)
    return ImageTk.PhotoImage(img)


def page_header(parent, banner_name, title, subtitle=None, icon='', width=880, height=140):
    """Themed banner strip + title row used at the top of every page."""
    wrap = ttk.Frame(parent, style='App.TFrame')
    wrap.pack(fill='x', pady=(0, 16))

    photo = _photo(banner_name, width, height)
    img_label = tk.Label(wrap, image=photo, bd=0)
    img_label.image = photo  # keep a reference so Tk doesn't garbage-collect it
    img_label.pack(fill='x')

    title_row = ttk.Frame(wrap, style='App.TFrame')
    title_row.pack(fill='x', pady=(10, 0))
    text = f'{icon}  {title}' if icon else title
    ttk.Label(title_row, text=text, style='SectionHeader.TLabel').pack(anchor='w')
    if subtitle:
        ttk.Label(title_row, text=subtitle, style='Muted.TLabel').pack(anchor='w', pady=(2, 0))
    return wrap


def immersive_page(parent, banner_name, title, subtitle=None, width=880, min_height=620,
                   page_theme=None):
    """Full-page themed background with title baked into the image and a content overlay."""
    palette = theme.PAGE_THEMES.get(page_theme, {})
    backdrop_bg = palette.get('backdrop', theme.IMMERSIVE_BACKDROP)
    border_color = palette.get('border', theme.IMMERSIVE_BORDER)

    container = tk.Frame(parent, bg=theme.TEAL_DARK, highlightthickness=0, bd=0)
    container.pack(fill='both', expand=True)

    photo = _photo(banner_name, width, min_height, title=title, subtitle=subtitle)

    canvas = tk.Canvas(container, highlightthickness=0, bd=0, bg='#0F172A')
    canvas.pack(fill='both', expand=True)
    canvas.create_image(0, 0, anchor='nw', image=photo, tags='bg')
    canvas.image = photo

    backdrop = tk.Frame(canvas, bg=border_color, highlightthickness=0, bd=0)
    body = tk.Frame(backdrop, bg=backdrop_bg, highlightthickness=0, bd=0)
    body.pack(fill='both', expand=True, padx=1, pady=1)

    body_y = int(min_height * 0.34)
    backdrop_window = canvas.create_window(16, body_y, window=backdrop, anchor='nw',
                                           width=max(340, width - 32))

    def _resize(event):
        canvas.coords('bg', 0, 0)
        new_w = max(340, event.width - 32)
        canvas.itemconfig(backdrop_window, width=new_w)

    canvas.bind('<Configure>', _resize)
    container.body = body
    container.is_immersive = True
    container.page_theme = page_theme
    body.is_immersive = True
    body.page_theme = page_theme
    return container


def hero_image(parent, banner_name, width, height):
    """A plain banner image with no title row - used on the login screen."""
    photo = _photo(banner_name, width, height)
    lbl = tk.Label(parent, image=photo, bd=0)
    lbl.image = photo
    return lbl


def badge(parent, text, bg, fg='white'):
    return theme.make_badge(parent, text, bg, fg)


def icon_button(parent, icon, text, command, style='Sidebar.TButton'):
    return ttk.Button(parent, text=f'{icon}   {text}', command=command, style=style)
