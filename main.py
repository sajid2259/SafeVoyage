import tkinter as tk
from tkinter import ttk, messagebox

from database.database import initialize_database, fetch_one, fetch_all, execute_query
from database.seed import seed_demo_data
from services.ticket_service import generate_ticket
from components import theme, widgets

CONTENT_W = 860  # content column width minus padding
IMMERSIVE_PAGES = {'buses', 'bookings', 'create_booking'}

NAV_ITEMS = [
    ('home', '\U0001F3E0', 'Home'),
    ('destinations', '\U0001F5FA', 'Featured Destinations'),
    ('packages', '\U0001F9F3', 'Tour Packages'),
    ('buses', '\U0001F68C', 'Bus Schedules'),
    ('insurance', '\U0001F6E1', 'Insurance Plans'),
    ('bookings', '\U0001F3AB', 'My Bookings'),
    ('create_booking', '\u2795', 'Create Booking'),
]


class SmartTourApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Smart Tour BD - Bangladesh Tour & Travel Booking')
        self.geometry('1180x740')
        self.minsize(980, 640)
        self.current_user = None
        self.active_key = None
        self.nav_buttons = {}
        theme.setup_style(self)
        self.show_login()

    # ------------------------------------------------------------------
    # Screen management helpers
    # ------------------------------------------------------------------
    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    # ------------------------------------------------------------------
    # Login
    # ------------------------------------------------------------------
    def show_login(self):
        self.unbind('<Return>')
        self.clear()
        self.configure(bg=theme.BG)

        outer = ttk.Frame(self, style='App.TFrame')
        outer.pack(fill='both', expand=True)

        scroller = ttk.Frame(outer, style='App.TFrame')
        scroller.pack(expand=True)

        hero = widgets.hero_image(scroller, 'login_hero', 900, 240)
        hero.pack(pady=(30, 0))

        ttk.Label(scroller, text='Smart Tour BD', style='HeroTitle.TLabel').pack(pady=(18, 2))
        ttk.Label(scroller, text='Plan your next Bangladesh adventure - tours, buses & more in one place.',
                  style='Subtitle.TLabel').pack(pady=(0, 20))

        login_card = widgets.card(scroller, padding=26)
        login_card.pack(pady=(0, 30))
        form = login_card.inner

        ttk.Label(form, text='Login to your account', style='CardTitle.TLabel').grid(
            row=0, column=0, columnspan=2, sticky='w', pady=(0, 14))

        ttk.Label(form, text='Username', style='CardBody.TLabel').grid(row=1, column=0, sticky='w', pady=8)
        self.username = ttk.Entry(form, width=32)
        self.username.grid(row=1, column=1, pady=8, padx=(12, 0))

        ttk.Label(form, text='Password', style='CardBody.TLabel').grid(row=2, column=0, sticky='w', pady=8)
        self.password = ttk.Entry(form, width=32, show='*')
        self.password.grid(row=2, column=1, pady=8, padx=(12, 0))

        ttk.Button(form, text='Login', style='Primary.TButton', command=self.login).grid(
            row=3, column=0, columnspan=2, sticky='ew', pady=(16, 8))

        ttk.Label(form, text='Demo logins - admin/admin123  \u2022  customer/customer123  \u2022  vendor/vendor123',
                  style='MutedCard.TLabel').grid(row=4, column=0, columnspan=2, pady=(4, 0))

        self.username.focus()
        self.bind('<Return>', lambda e: self.login())

    def login(self):
        user = fetch_one(
            'SELECT id,username,password,full_name,email,phone,role FROM users WHERE username=? AND is_active=1',
            (self.username.get().strip(),)
        )
        if not user or user['password'] != self.password.get():
            messagebox.showerror('Login failed', 'Invalid username or password.')
            return
        self.current_user = user
        self.show_dashboard()

    # ------------------------------------------------------------------
    # Dashboard shell: top bar + sidebar + content area
    # ------------------------------------------------------------------
    def show_dashboard(self):
        self.unbind('<Return>')
        self.clear()
        self.configure(bg=theme.BG)

        # ---- Top bar ----
        top = tk.Frame(self, bg=theme.CARD_BG, height=58)
        top.pack(fill='x', side='top')
        top.pack_propagate(False)
        brand = ttk.Frame(top, style='Topbar.TFrame')
        brand.pack(side='left', padx=20)
        tk.Label(brand, text='\U0001F30D', font=(theme.FONT_FAMILY, 18), bg=theme.CARD_BG,
                 fg=theme.TEAL).pack(side='left')
        ttk.Label(brand, text='Smart Tour BD', style='CardTitle.TLabel').pack(side='left', padx=(8, 0))

        user_area = ttk.Frame(top, style='Topbar.TFrame')
        user_area.pack(side='right', padx=20)
        ttk.Button(user_area, text='\U0001F6AA  Logout', style='Secondary.TButton',
                   command=self.show_login).pack(side='right')
        role_badge = widgets.badge(user_area, self.current_user['role'].capitalize(),
                                    bg=theme.TEAL if self.current_user['role'] == 'admin' else theme.SKY)
        role_badge.pack(side='right', padx=10)
        ttk.Label(user_area, text=f"Welcome, {self.current_user['full_name']}",
                  style='CardBody.TLabel', background=theme.CARD_BG).pack(side='right', padx=10)

        # ---- Body: sidebar + content ----
        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill='both', expand=True)

        sidebar = tk.Frame(body, bg=theme.TEAL_DARK, width=230)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text='\u2708  Smart Tour BD', bg=theme.TEAL_DARK, fg='white',
                 font=theme.font(13, 'bold')).pack(anchor='w', padx=18, pady=(20, 2))
        tk.Label(sidebar, text='Bangladesh Travel Companion', bg=theme.TEAL_DARK, fg=theme.SKY_LIGHT,
                 font=theme.font(9)).pack(anchor='w', padx=18, pady=(0, 20))

        self.nav_buttons = {}
        for key, icon, label in NAV_ITEMS:
            btn = ttk.Button(sidebar, text=f'{icon}   {label}', style='Sidebar.TButton',
                              command=lambda k=key: self.go(k))
            btn.pack(fill='x', padx=10, pady=2)
            self.nav_buttons[key] = btn

        scroll_container = tk.Frame(body, bg=theme.BG)
        scroll_container.pack(side='left', fill='both', expand=True)
        canvas = tk.Canvas(scroll_container, bg=theme.BG, highlightthickness=0)
        vscroll = ttk.Scrollbar(scroll_container, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vscroll.set)
        canvas.pack(side='left', fill='both', expand=True)
        vscroll.pack(side='right', fill='y')

        self.content = ttk.Frame(canvas, style='App.TFrame', padding=24)
        window_id = canvas.create_window((0, 0), window=self.content, anchor='nw')

        def _on_configure(event):
            canvas.configure(scrollregion=canvas.bbox('all'))
        self.content.bind('<Configure>', _on_configure)

        def _on_canvas_resize(event):
            canvas.itemconfig(window_id, width=event.width)
        canvas.bind('<Configure>', _on_canvas_resize)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')
        canvas.bind_all('<MouseWheel>', _on_mousewheel)

        self.go('home')

    def go(self, key):
        self.active_key = key
        for k, btn in self.nav_buttons.items():
            btn.configure(style='SidebarActive.TButton' if k == key else 'Sidebar.TButton')
        for c in self.content.winfo_children():
            c.destroy()
        self.content.configure(padding=0 if key in IMMERSIVE_PAGES else 24)
        pages = {
            'home': self.render_home,
            'destinations': self.show_destinations,
            'packages': self.show_packages,
            'buses': self.show_buses,
            'insurance': self.show_insurance,
            'bookings': self.show_bookings,
            'create_booking': self.create_booking,
        }
        pages[key]()

    def _content_size(self):
        width = max(CONTENT_W, self.winfo_width() - 234)
        height = max(600, self.winfo_height() - 58)
        return width, height

    # kept for backward compatibility with any external caller expecting the
    # old name
    def render_page(self, func):
        for c in self.content.winfo_children():
            c.destroy()
        func()

    # ------------------------------------------------------------------
    # Pages
    # ------------------------------------------------------------------
    def render_home(self):
        role = self.current_user['role']
        banner = 'admin_hero' if role == 'admin' else 'customer_hero'
        widgets.page_header(self.content, banner, f"Welcome, {self.current_user['full_name']}",
                             'Here is what is happening across Smart Tour BD right now.',
                             width=CONTENT_W, height=150)

        stats = ttk.Frame(self.content, style='App.TFrame')
        stats.pack(fill='x', pady=(0, 22))
        cards = [
            ('\U0001F5FA', 'Destinations', fetch_one('SELECT COUNT(*) c FROM destinations')['c'], theme.TEAL),
            ('\U0001F9F3', 'Tour Packages', fetch_one('SELECT COUNT(*) c FROM tour_packages')['c'], theme.SUNSET),
            ('\U0001F4BA', 'Seats Available', fetch_one('SELECT COALESCE(SUM(available_seats),0) c FROM tour_packages')['c'], theme.SKY),
            ('\U0001F68C', 'Bus Seats Free', fetch_one('SELECT COUNT(*) c FROM bus_seats WHERE is_available=1')['c'], theme.SUCCESS),
        ]
        for icon, label, value, accent in cards:
            c = widgets.stat_card(stats, icon, label, value, accent)
            c.pack(side='left', fill='both', expand=True, padx=6)

        ttk.Label(self.content, text='Featured Destinations', style='SectionHeader.TLabel').pack(
            anchor='w', pady=(6, 12))
        grid = ttk.Frame(self.content, style='App.TFrame')
        grid.pack(fill='x')
        rows = fetch_all('SELECT name,city,country,description FROM destinations WHERE is_featured=1 ORDER BY name')
        for i, d in enumerate(rows):
            col = i % 3
            if col == 0:
                row_frame = ttk.Frame(grid, style='App.TFrame')
                row_frame.pack(fill='x', pady=6)
            dcard = widgets.card(row_frame, padding=14)
            dcard.pack(side='left', fill='both', expand=True, padx=6)
            ttk.Label(dcard.inner, text=d['name'], style='CardTitle.TLabel').pack(anchor='w')
            ttk.Label(dcard.inner, text=f"{d['city']}, {d['country']}", style='MutedCard.TLabel').pack(anchor='w', pady=(1, 6))
            ttk.Label(dcard.inner, text=d['description'], style='CardBody.TLabel', wraplength=230,
                      justify='left').pack(anchor='w')

    def show_destinations(self):
        widgets.page_header(self.content, 'destinations_hero', 'Featured Destinations',
                             'Popular places to visit across Bangladesh.', width=CONTENT_W, height=140)
        tree = self.make_tree(self.content, ('Name', 'City', 'Country', 'Description'))
        for d in fetch_all('SELECT name,city,country,description FROM destinations ORDER BY name'):
            tree.insert('', 'end', values=(d['name'], d['city'], d['country'], d['description']))

    def show_packages(self):
        widgets.page_header(self.content, 'packages_hero', 'Tour Packages',
                             'Curated multi-day trips with everything arranged for you.', width=CONTENT_W, height=140)
        tree = self.make_tree(self.content, ('Package', 'Destination', 'Days', 'Price', 'Available Seats', 'Description'))
        rows = fetch_all('''SELECT t.name package, d.name destination, t.duration_days days, t.price,
                                    t.available_seats, t.description
                             FROM tour_packages t JOIN destinations d ON d.id=t.destination_id ORDER BY t.price''')
        for r in rows:
            tree.insert('', 'end', values=(r['package'], r['destination'], r['days'], f"\u09f3{r['price']:,.0f}",
                                            r['available_seats'], r['description']))

    def show_buses(self):
        w, h = self._content_size()
        page = widgets.immersive_page(
            self.content, 'bus_page', 'Bus Schedules',
            'Book a comfortable coach to your next destination.',
            width=w, min_height=h, page_theme='bus')
        tree = self.make_tree(page.body, ('Brand', 'Model', 'Route', 'Departure', 'Arrival', 'Fare', 'Seats Free'))
        rows = fetch_all('''SELECT b.brand, b.bus_number model, s.origin||' -> '||s.destination route,
                                    s.departure_at, s.arrival_at, s.fare,
                                    (SELECT COUNT(*) FROM bus_seats bs WHERE bs.schedule_id=s.id AND bs.is_available=1) seats
                             FROM bus_schedules s JOIN buses b ON b.id=s.bus_id''')
        for r in rows:
            tree.insert('', 'end', values=(r['brand'], r['model'], r['route'], r['departure_at'], r['arrival_at'],
                                            f"\u09f3{r['fare']:,.0f}", r['seats']))

    def show_insurance(self):
        widgets.page_header(self.content, 'shield_hero', 'Insurance Plans',
                             'Optional protection for peace of mind on the road.', width=CONTENT_W, height=140)
        tree = self.make_tree(self.content, ('Plan', 'Coverage', 'Price', 'Days'))
        for r in fetch_all('SELECT name,coverage,price,duration_days FROM insurance_plans ORDER BY price'):
            tree.insert('', 'end', values=(r['name'], r['coverage'], f"\u09f3{r['price']:,.0f}", r['duration_days']))

    def show_bookings(self):
        w, h = self._content_size()
        page = widgets.immersive_page(
            self.content, 'bookings_page', 'My Bookings',
            'Your confirmed trips, all in one place.',
            width=w, min_height=h, page_theme='bookings')
        tree = self.make_tree(page.body, ('ID', 'Type', 'Amount', 'Status', 'Booked At', 'Travel Date'))
        rows = fetch_all('SELECT id,booking_type,amount,status,booking_date,travel_date FROM bookings WHERE user_id=? ORDER BY id DESC',
                          (self.current_user['id'],))
        for r in rows:
            tree.insert('', 'end', values=(r['id'], r['booking_type'], f"\u09f3{r['amount']:,.0f}", r['status'],
                                            r['booking_date'], r['travel_date'] or '-'))

    def create_booking(self):
        w, h = self._content_size()
        page = widgets.immersive_page(
            self.content, 'create_booking_page', 'Create Booking',
            'Choose a package and confirm - your Bangladesh trip starts here.',
            width=w, min_height=h, page_theme='create_booking')
        packages = fetch_all('SELECT id,name,price FROM tour_packages ORDER BY name')
        if not packages:
            ttk.Label(page.body, text='No packages available.', style='Muted.TLabel').pack()
            return

        form_card = widgets.card(page.body, padding=20, immersive=True,
                                  page_theme=getattr(page.body, 'page_theme', None))
        form_card.pack(fill='x')
        form = form_card.inner
        ttk.Label(form, text='Booking Details', style='CardTitle.TLabel').grid(
            row=0, column=0, columnspan=2, sticky='w', pady=(0, 12))

        ttk.Label(form, text='Package', style='CardBody.TLabel').grid(row=1, column=0, sticky='w', padx=5, pady=6)
        combo = ttk.Combobox(form, state='readonly', width=48,
                              values=[f"{p['id']} | {p['name']} | \u09f3{p['price']:,.0f}" for p in packages])
        combo.grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text='Travel date (YYYY-MM-DD)', style='CardBody.TLabel').grid(row=2, column=0, sticky='w', padx=5, pady=6)
        date_entry = ttk.Entry(form, width=30)
        date_entry.insert(0, '2026-08-25')
        date_entry.grid(row=2, column=1, sticky='w', padx=5, pady=6)

        ttk.Label(form, text='Passenger name', style='CardBody.TLabel').grid(row=3, column=0, sticky='w', padx=5, pady=6)
        passenger = ttk.Entry(form, width=48)
        passenger.insert(0, self.current_user['full_name'])
        passenger.grid(row=3, column=1, padx=5, pady=6)

        def save():
            if not combo.get() or not passenger.get().strip():
                messagebox.showwarning('Missing data', 'Select a package and enter passenger name.')
                return
            pid = int(combo.get().split('|')[0].strip())
            p = fetch_one('SELECT price FROM tour_packages WHERE id=?', (pid,))
            booking_id = execute_query(
                'INSERT INTO bookings(user_id,booking_type,reference_id,travel_date,amount,status) VALUES(?,?,?,?,?,?)',
                (self.current_user['id'], 'tour', pid, date_entry.get().strip(), p['price'], 'confirmed'))
            execute_query('INSERT INTO booking_passengers(booking_id,full_name) VALUES(?,?)',
                          (booking_id, passenger.get().strip()))
            execute_query('INSERT INTO payments(booking_id,transaction_id,method,amount,status,paid_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)',
                          (booking_id, f'SV-{booking_id:06d}', 'Demo Payment', p['price'], 'paid'))
            execute_query('INSERT INTO notifications(user_id,title,message) VALUES(?,?,?)',
                          (self.current_user['id'], 'Booking confirmed', f'Booking #{booking_id} has been confirmed.'))
            try:
                ticket_path = generate_ticket(booking_id)
            except Exception as exc:
                ticket_path = None
                messagebox.showwarning('Ticket warning', f'Booking saved, but ticket could not be generated: {exc}')
            if ticket_path:
                messagebox.showinfo('Success', f'Booking #{booking_id} created successfully.\nTicket: {ticket_path}')
            self.go('bookings')

        ttk.Button(form, text='Confirm Booking', style='Accent.TButton', command=save).grid(
            row=4, column=0, columnspan=2, pady=(16, 4))

    # ------------------------------------------------------------------
    # Shared widgets
    # ------------------------------------------------------------------
    def make_tree(self, parent, columns):
        immersive = getattr(parent, 'is_immersive', False)
        page_theme = getattr(parent, 'page_theme', None)
        outer = widgets.card(parent, padding=10, immersive=immersive, page_theme=page_theme)
        outer.pack(fill='both', expand=True)
        frame = outer.inner
        heading_style = {
            'bus': 'Bus.Treeview.Heading',
            'bookings': 'Bookings.Treeview.Heading',
            'create_booking': 'CreateBooking.Treeview.Heading',
        }.get(page_theme, 'Treeview.Heading')
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=14)
        y = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        x = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        for c in columns:
            tree.heading(c, text=c, style=heading_style)
            tree.column(c, width=140, anchor='w')
        tree.pack(side='left', fill='both', expand=True)
        y.pack(side='right', fill='y')
        x.pack(side='bottom', fill='x')
        return tree


def main():
    initialize_database()
    seed_demo_data()
    app = SmartTourApp()
    app.mainloop()


if __name__ == '__main__':
    main()
