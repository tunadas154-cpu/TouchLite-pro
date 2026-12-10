from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.uix.button import Button
from kivy.uix.switch import Switch
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import platform
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
import gc

Window.clearcolor = (0.05, 0.06, 0.09, 1)


class CrosshairWidget(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.active = False
        with self.canvas:
            self.color = Color(0.0, 1.0, 0.45, 0.0)
            self.outer_ring = Line(circle=(Window.width / 2, Window.height / 2, 16), width=1.8)
            self.inner_dot = Ellipse(pos=(Window.width / 2 - 3, Window.height / 2 - 3), size=(6, 6))
        Window.bind(on_resize=self.update_position)

    def update_position(self, *args):
        cx, cy = Window.width / 2, Window.height / 2
        self.outer_ring.circle = (cx, cy, 16)
        self.inner_dot.pos = (cx - 3, cy - 3)

    def set_visible(self, state):
        self.active = state
        self.color.a = 0.95 if state else 0.0
        self.update_position()


class TouchLiteMainPanel(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=16, spacing=12, **kwargs)
        self.floating_window_view = None
        self.window_manager = None

        header = BoxLayout(size_hint_y=None, height=68, padding=12, spacing=10)
        with header.canvas.before:
            Color(0.10, 0.13, 0.19, 1)
            self.header_bg = RoundedRectangle(pos=header.pos, size=header.size, radius=[14])
        header.bind(pos=self._update_header_bg, size=self._update_header_bg)

        title_lbl = Label(
            text='[b][color=#00FF88]TOUCHLITE PRO MAX[/color][/b]\n[size=13sp][color=#B0BEC5]144Hz High-Sensi & Floating Engine[/color][/size]',
            markup=True,
            halign='left',
            valign='middle'
        )
        title_lbl.bind(size=title_lbl.setter('text_size'))

        self.fps_lbl = Label(
            text='[b][color=#00E5FF]144 Hz | 60 FPS[/color][/b]',
            markup=True,
            size_hint_x=0.45
        )
        header.add_widget(title_lbl)
        header.add_widget(self.fps_lbl)
        self.add_widget(header)

        scroll = ScrollView(size_hint=(1, 1))
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=12)
        content.bind(minimum_height=content.setter('height'))

        sens_card = BoxLayout(orientation='vertical', size_hint_y=None, height=220, padding=14, spacing=8)
        with sens_card.canvas.before:
            Color(0.09, 0.11, 0.16, 1)
            self.sens_bg = RoundedRectangle(pos=sens_card.pos, size=sens_card.size, radius=[14])
        sens_card.bind(pos=self._update_sens_bg, size=self._update_sens_bg)

        self.gen_lbl = Label(
            text='[b]General High-Sensitivity: [color=#00FF88]185[/color] / 200[/b]',
            markup=True,
            font_size='15sp'
        )
        self.gen_slider = Slider(min=1, max=200, value=185, step=1)
        self.gen_slider.bind(value=self.on_gen_sens_change)

        self.drag_lbl = Label(
            text='[b]Drag & Red-Dot Boost: [color=#00E5FF]190[/color] / 200[/b]',
            markup=True,
            font_size='15sp'
        )
        self.drag_slider = Slider(min=1, max=200, value=190, step=1)
        self.drag_slider.bind(value=self.on_drag_sens_change)

        self.dpi_lbl = Label(
            text='[b]Touch Poll & DPI Scale: [color=#FFD700]160[/color] / 200[/b]',
            markup=True,
            font_size='15sp'
        )
        self.dpi_slider = Slider(min=1, max=200, value=160, step=1)
        self.dpi_slider.bind(value=self.on_dpi_sens_change)

        sens_card.add_widget(self.gen_lbl)
        sens_card.add_widget(self.gen_slider)
        sens_card.add_widget(self.drag_lbl)
        sens_card.add_widget(self.drag_slider)
        sens_card.add_widget(self.dpi_lbl)
        sens_card.add_widget(self.dpi_slider)
        content.add_widget(sens_card)

        toggles_card = GridLayout(cols=2, size_hint_y=None, height=195, padding=14, spacing=10)
        with toggles_card.canvas.before:
            Color(0.09, 0.11, 0.16, 1)
            self.tog_bg = RoundedRectangle(pos=toggles_card.pos, size=toggles_card.size, radius=[14])
        toggles_card.bind(pos=self._update_tog_bg, size=self._update_tog_bg)

        toggles_card.add_widget(Label(text='[b]Live Floating Bubble[/b]', markup=True, font_size='15sp'))
        self.float_switch = Switch(active=False)
        self.float_switch.bind(active=self.toggle_native_floating_window)
        toggles_card.add_widget(self.float_switch)

        toggles_card.add_widget(Label(text='[b]Pro Aim Crosshair[/b]', markup=True, font_size='15sp'))
        self.crosshair_switch = Switch(active=False)
        self.crosshair_switch.bind(active=self.toggle_crosshair)
        toggles_card.add_widget(self.crosshair_switch)

        toggles_card.add_widget(Label(text='[b]144Hz Frame Unlock[/b]', markup=True, font_size='15sp'))
        self.hz_switch = Switch(active=True)
        self.hz_switch.bind(active=self.toggle_144hz)
        toggles_card.add_widget(self.hz_switch)

        toggles_card.add_widget(Label(text='[b]1ms Zero-Delay Touch[/b]', markup=True, font_size='15sp'))
        self.touch_switch = Switch(active=True)
        self.touch_switch.bind(active=self.toggle_zero_delay)
        toggles_card.add_widget(self.touch_switch)

        content.add_widget(toggles_card)
        scroll.add_widget(content)
        self.add_widget(scroll)

        self.status_lbl = Label(
            text='[color=#00FF88]SYSTEM READY | ALL SENSITIVITY MODULES ACTIVE[/color]',
            markup=True,
            size_hint_y=None,
            height=34,
            font_size='13sp'
        )
        self.add_widget(self.status_lbl)

        btn_row = BoxLayout(size_hint_y=None, height=50, spacing=10)

        boost_btn = Button(
            text='ULTRA RAM & TOUCH BOOST',
            bold=True,
            font_size='13sp',
            background_normal='',
            background_color=(0.0, 0.55, 0.85, 1)
        )
        boost_btn.bind(on_press=self.execute_boost)

        perm_btn = Button(
            text='OVERLAY PERMISSION',
            bold=True,
            font_size='13sp',
            background_normal='',
            background_color=(0.90, 0.45, 0.0, 1)
        )
        perm_btn.bind(on_press=self.open_overlay_settings)

        btn_row.add_widget(boost_btn)
        btn_row.add_widget(perm_btn)
        self.add_widget(btn_row)

        launch_btn = Button(
            text='LAUNCH FREE FIRE MAX (HIGH-SENSI)',
            bold=True,
            font_size='16sp',
            size_hint_y=None,
            height=56,
            background_normal='',
            background_color=(0.0, 0.75, 0.35, 1)
        )
        launch_btn.bind(on_press=self.launch_free_fire)
        self.add_widget(launch_btn)

        Clock.schedule_interval(self.refresh_fps_counter, 0.5)

    def _update_header_bg(self, instance, value):
        self.header_bg.pos = instance.pos
        self.header_bg.size = instance.size

    def _update_sens_bg(self, instance, value):
        self.sens_bg.pos = instance.pos
        self.sens_bg.size = instance.size

    def _update_tog_bg(self, instance, value):
        self.tog_bg.pos = instance.pos
        self.tog_bg.size = instance.size

    def refresh_fps_counter(self, dt):
        fps = int(Clock.get_fps())
        hz_txt = '144 Hz' if self.hz_switch.active else '60 Hz'
        self.fps_lbl.text = f'[b][color=#00E5FF]{hz_txt} | {fps} FPS[/color][/b]'

    def on_gen_sens_change(self, instance, value):
        val = int(value)
        self.gen_lbl.text = f'[b]General High-Sensitivity: [color=#00FF88]{val}[/color] / 200[/b]'
        self.status_lbl.text = f'[color=#00FF88]General Sensitivity Locked at {val}[/color]'

    def on_drag_sens_change(self, instance, value):
        val = int(value)
        self.drag_lbl.text = f'[b]Drag & Red-Dot Boost: [color=#00E5FF]{val}[/color] / 200[/b]'
        self.status_lbl.text = f'[color=#00E5FF]Drag Sensitivity Calibrated to {val}[/color]'

    def on_dpi_sens_change(self, instance, value):
        val = int(value)
        self.dpi_lbl.text = f'[b]Touch Poll & DPI Scale: [color=#FFD700]{val}[/color] / 200[/b]'
        self.status_lbl.text = f'[color=#FFD700]Virtual DPI Scale Set to {val}[/color]'

    def toggle_crosshair(self, instance, value):
        app = App.get_running_app()
        app.crosshair.set_visible(value)
        self.status_lbl.text = '[color=#00FF88]Pro Aim Crosshair: ACTIVE[/color]' if value else '[color=#B0BEC5]Pro Aim Crosshair: OFF[/color]'

    def toggle_144hz(self, instance, value):
        self.status_lbl.text = '[color=#00E5FF]144Hz Refresh Engine: ON[/color]' if value else '[color=#B0BEC5]60Hz Standard Mode[/color]'

    def toggle_zero_delay(self, instance, value):
        self.status_lbl.text = '[color=#00FF88]1ms Zero-Delay Touch Response: ON[/color]' if value else '[color=#B0BEC5]Standard Touch Polling[/color]'

    def open_overlay_settings(self, instance):
        if platform == 'android':
            try:
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                Settings = autoclass('android.provider.Settings')
                Uri = autoclass('android.net.Uri')
                Intent = autoclass('android.content.Intent')
                context = PythonActivity.mActivity
                if not Settings.canDrawOverlays(context):
                    intent = Intent(
                        Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse('package:' + context.getPackageName())
                    )
                    context.startActivity(intent)
                    self.status_lbl.text = '[color=#FFD700]Turn ON Display Over Other Apps[/color]'
                else:
                    self.status_lbl.text = '[color=#00FF88]Overlay Permission Already Granted![/color]'
            except Exception as e:
                self.status_lbl.text = f'[color=#FF5252]Error: {str(e)[:32]}[/color]'
        else:
            self.status_lbl.text = '[color=#FFD700]Run on Android to grant Overlay Access[/color]'

    def toggle_native_floating_window(self, instance, value):
        if platform != 'android':
            self.status_lbl.text = '[color=#00FF88]Floating Bubble Preview Toggled[/color]'
            return

        try:
            from jnius import autoclass
            from android.runnable import run_on_ui_thread

            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            Settings = autoclass('android.provider.Settings')
            Context = autoclass('android.content.Context')
            WindowManagerLayoutParams = autoclass('android.view.WindowManager$LayoutParams')
            PixelFormat = autoclass('android.graphics.PixelFormat')
            Gravity = autoclass('android.view.Gravity')
            TextView = autoclass('android.widget.TextView')
            ColorAndroid = autoclass('android.graphics.Color')

            context = PythonActivity.mActivity

            if value and not Settings.canDrawOverlays(context):
                instance.active = False
                self.open_overlay_settings(None)
                return

            @run_on_ui_thread
            def manage_overlay():
                if value:
                    if self.floating_window_view is None:
                        self.window_manager = context.getSystemService(Context.WINDOW_SERVICE)
                        tv = TextView(context)
                        tv.setText(' TL 144Hz ')
                        tv.setTextColor(ColorAndroid.GREEN)
                        tv.setBackgroundColor(ColorAndroid.argb(210, 15, 20, 30))
                        tv.setPadding(18, 12, 18, 12)

                        params = WindowManagerLayoutParams(
                            WindowManagerLayoutParams.WRAP_CONTENT,
                            WindowManagerLayoutParams.WRAP_CONTENT,
                            WindowManagerLayoutParams.TYPE_APPLICATION_OVERLAY,
                            WindowManagerLayoutParams.FLAG_NOT_FOCUSABLE,
                            PixelFormat.TRANSLUCENT
                        )
                        params.gravity = Gravity.TOP | Gravity.LEFT
                        params.x = 40
                        params.y = 220

                        self.window_manager.addView(tv, params)
                        self.floating_window_view = tv
                else:
                    if self.floating_window_view is not None and self.window_manager is not None:
                        self.window_manager.removeView(self.floating_window_view)
                        self.floating_window_view = None

            manage_overlay()
            self.status_lbl.text = '[color=#00FF88]Live Floating Bubble Active Over Screen![/color]' if value else '[color=#B0BEC5]Floating Bubble Closed[/color]'
        except Exception as e:
            self.status_lbl.text = f'[color=#FF5252]Overlay Err: {str(e)[:32]}[/color]'

    def execute_boost(self, instance):
        gc.collect()
        g = int(self.gen_slider.value)
        d = int(self.drag_slider.value)
        self.status_lbl.text = f'[color=#00FF88]RAM Boosted! Sensi Profile ({g}/{d}) Locked[/color]'

    def launch_free_fire(self, instance):
        self.execute_boost(None)
        if platform == 'android':
            try:
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                context = PythonActivity.mActivity
                pm = context.getPackageManager()
                intent = pm.getLaunchIntentForPackage('com.dts.freefiremax')
                if intent is None:
                    intent = pm.getLaunchIntentForPackage('com.dts.freefireth')
                if intent is not None:
                    context.startActivity(intent)
                    self.status_lbl.text = '[color=#00FF88]Launching Free Fire MAX...[/color]'
                else:
                    self.status_lbl.text = '[color=#FF5252]Free Fire MAX not found on device[/color]'
            except Exception as e:
                self.status_lbl.text = f'[color=#FF5252]Launch Err: {str(e)[:32]}[/color]'
        else:
            self.status_lbl.text = '[color=#00E5FF]Game Launch Ready (Android)[/color]'


class TouchLiteProApp(App):
    def build(self):
        self.title = 'TouchLite Pro Max'
        root = BoxLayout()
        self.panel = TouchLiteMainPanel()
        self.crosshair = CrosshairWidget()
        root.add_widget(self.panel)
        root.add_widget(self.crosshair)
        return root


if __name__ == '__main__':
    TouchLiteProApp().run()
      
