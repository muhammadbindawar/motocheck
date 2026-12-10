"""
MotoCheck - Motorcycle Pre-Ride Inspection and Fault Checklist (Mobile App)
==========================================================================
Generative AI Term Project - BSCBM 1E, Superior University
Student: Muhammad Bin Dawar (SU92-BSCBM-F26-256)

Built with Python + Flet (runs on Android, iOS, Windows and the web).

Screens (bottom navigation bar):
    1. Home        - bike details, last inspection result, start button
    2. Inspect     - the pre-ride checklist (OK / Fault / N/A for each item)
    3. History     - all saved inspections
    4. AI Mechanic - Gemini AI explains faults and problems (offline tips if no internet)

Run on PC:      flet run            (from the project folder)
Run on phone:   flet run --android  (scan the QR code with the Flet app)
Build APK:      flet build apk
"""

import flet as ft

from ai_mechanic import get_advice
from checklist_data import CATEGORIES, CHECKLIST, SEVERITY_INFO, items_in_category
from inspection import (
    STATUS_FAULT,
    VERDICTS,
    build_record,
    count_checked,
    list_faults,
    new_results,
    unchecked_items,
)
from storage import DEFAULT_MODEL, Store

SEVERITY_COLORS = {
    "critical": ft.Colors.RED_600,
    "major": ft.Colors.ORANGE_700,
    "minor": ft.Colors.AMBER_700,
}
VERDICT_COLORS = {
    "red": ft.Colors.RED_600,
    "orange": ft.Colors.ORANGE_700,
    "amber": ft.Colors.AMBER_800,
    "green": ft.Colors.GREEN_700,
}
VERDICT_ICONS = {
    "unsafe": ft.Icons.BLOCK,
    "caution": ft.Icons.WARNING_AMBER,
    "safe_minor": ft.Icons.INFO,
    "safe": ft.Icons.CHECK_CIRCLE,
}

TAB_HOME, TAB_INSPECT, TAB_HISTORY, TAB_AI = 0, 1, 2, 3


class MotoCheckApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.store = Store()

        # State that must survive switching between tabs
        self.results = new_results()      # current (unsaved) checklist answers
        self.odometer_value = ""
        self.ai_faults = []               # faults sent to the AI Mechanic
        self.ai_faults_label = ""
        self.ai_question = ""
        self.ai_answer_text = ""
        self.ai_source = ""
        self.current_tab = TAB_HOME

        self.setup_page()

    # ------------------------------------------------------------------
    # Page layout
    # ------------------------------------------------------------------
    def setup_page(self):
        page = self.page
        page.title = "MotoCheck - Pre-Ride Inspection"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=ft.Colors.DEEP_ORANGE)
        page.padding = 0
        try:  # phone-sized window when testing on a PC
            page.window.width = 420
            page.window.height = 820
        except Exception:
            pass

        page.appbar = ft.AppBar(
            leading=ft.Icon(ft.Icons.TWO_WHEELER),
            title=ft.Text("MotoCheck", weight=ft.FontWeight.BOLD),
            bgcolor=ft.Colors.DEEP_ORANGE_700,
            color=ft.Colors.WHITE,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.SETTINGS,
                    icon_color=ft.Colors.WHITE,
                    tooltip="Bike & AI settings",
                    on_click=self.open_settings,
                )
            ],
        )
        page.navigation_bar = ft.NavigationBar(
            selected_index=TAB_HOME,
            on_change=lambda e: self.show_tab(e.control.selected_index),
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED,
                                            selected_icon=ft.Icons.HOME, label="Home"),
                ft.NavigationBarDestination(icon=ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED,
                                            selected_icon=ft.Icons.ASSIGNMENT_TURNED_IN,
                                            label="Inspect"),
                ft.NavigationBarDestination(icon=ft.Icons.HISTORY_OUTLINED,
                                            selected_icon=ft.Icons.HISTORY, label="History"),
                ft.NavigationBarDestination(icon=ft.Icons.SMART_TOY_OUTLINED,
                                            selected_icon=ft.Icons.SMART_TOY,
                                            label="AI Mechanic"),
            ],
        )
        self.body = ft.Container(expand=True, padding=12)
        page.add(ft.SafeArea(content=self.body, expand=True))
        self.show_tab(TAB_HOME)

    def show_tab(self, index):
        self.current_tab = index
        self.page.navigation_bar.selected_index = index
        views = [self.home_view, self.inspect_view, self.history_view, self.ai_view]
        self.body.content = views[index]()
        self.page.update()

    def snack(self, message):
        self.page.show_dialog(ft.SnackBar(content=ft.Text(message)))

    # ------------------------------------------------------------------
    # 1) HOME
    # ------------------------------------------------------------------
    def home_view(self):
        bike = self.store.bike
        last = self.store.last_inspection()

        bike_card = ft.Card(
            content=ft.Container(
                padding=16,
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.TWO_WHEELER, size=48, color=ft.Colors.DEEP_ORANGE_700),
                        ft.Column(
                            [
                                ft.Text(bike.get("name") or "My Motorcycle",
                                        size=20, weight=ft.FontWeight.BOLD),
                                ft.Text(f"Reg. No: {bike.get('reg_no') or 'not added'}",
                                        color=ft.Colors.GREY_700),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ft.IconButton(icon=ft.Icons.EDIT, tooltip="Edit bike",
                                      on_click=self.open_settings),
                    ]
                ),
            )
        )

        if last:
            verdict = VERDICTS[last["verdict"]]
            color = VERDICT_COLORS[verdict["color"]]
            last_card = ft.Container(
                padding=16,
                border_radius=12,
                bgcolor=ft.Colors.with_opacity(0.12, color),
                border=ft.Border.all(1, color),
                on_click=lambda e: self.show_record_dialog(last, 0),
                content=ft.Column(
                    [
                        ft.Text("Last inspection", size=12, color=ft.Colors.GREY_700),
                        ft.Row([
                            ft.Icon(VERDICT_ICONS[last["verdict"]], color=color, size=30),
                            ft.Text(verdict["title"], size=18, weight=ft.FontWeight.BOLD,
                                    color=color, expand=True),
                        ]),
                        ft.Text(f"{last['date']}  |  {len(last['faults'])} fault(s)"
                                + (f"  |  {last['odometer']} km" if last["odometer"] else "")),
                        ft.Text("Tap to see details", size=12, italic=True,
                                color=ft.Colors.GREY_600),
                    ],
                    spacing=4,
                ),
            )
        else:
            last_card = ft.Container(
                padding=16,
                border_radius=12,
                bgcolor=ft.Colors.GREY_100,
                content=ft.Text("No inspection yet. Do your first pre-ride check now!"),
            )

        in_progress = count_checked(self.results)
        start_label = (f"Continue Check ({in_progress}/{len(CHECKLIST)})"
                       if in_progress else "Start Pre-Ride Check")

        return ft.Column(
            [
                bike_card,
                last_card,
                ft.FilledButton(
                    content=ft.Text(start_label, size=16),
                    icon=ft.Icons.PLAY_ARROW,
                    height=54,
                    on_click=lambda e: self.show_tab(TAB_INSPECT),
                ),
                ft.Row(
                    [
                        self.stat_box("Inspections", str(len(self.store.inspections))),
                        self.stat_box("Checklist items", str(len(CHECKLIST))),
                    ]
                ),
                ft.Container(
                    padding=12,
                    border_radius=12,
                    bgcolor=ft.Colors.BLUE_50,
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, color=ft.Colors.BLUE_700),
                            ft.Text(
                                "A 2-minute check before every ride can catch brake, tyre "
                                "and chain problems before they cause an accident.",
                                size=13, expand=True,
                            ),
                        ]
                    ),
                ),
            ],
            spacing=14,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def stat_box(self, label, value):
        return ft.Container(
            expand=True,
            padding=12,
            border_radius=12,
            bgcolor=ft.Colors.DEEP_ORANGE_50,
            content=ft.Column(
                [
                    ft.Text(value, size=24, weight=ft.FontWeight.BOLD,
                            color=ft.Colors.DEEP_ORANGE_800),
                    ft.Text(label, size=12, color=ft.Colors.GREY_700),
                ],
                spacing=0,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    # ------------------------------------------------------------------
    # 2) INSPECT (the checklist)
    # ------------------------------------------------------------------
    def inspect_view(self):
        self.progress_bar = ft.ProgressBar(value=0, color=ft.Colors.DEEP_ORANGE_700,
                                           bgcolor=ft.Colors.GREY_200)
        self.progress_text = ft.Text(size=13)

        odometer = ft.TextField(
            label="Odometer reading (km) - optional",
            value=self.odometer_value,
            keyboard_type=ft.KeyboardType.NUMBER,
            prefix_icon=ft.Icons.SPEED,
            dense=True,
            on_change=lambda e: setattr(self, "odometer_value", e.control.value),
        )

        rows = [odometer]
        for category in CATEGORIES:
            rows.append(ft.Container(
                padding=ft.Padding.only(top=10),
                content=ft.Text(category, size=17, weight=ft.FontWeight.BOLD,
                                color=ft.Colors.DEEP_ORANGE_800),
            ))
            for item in items_in_category(category):
                rows.append(self.item_card(item))

        rows.append(ft.FilledButton(content=ft.Text("Finish & Save Inspection", size=16),
                                    icon=ft.Icons.SAVE, height=52,
                                    on_click=self.finish_inspection))
        rows.append(ft.TextButton(content=ft.Text("Reset checklist"), icon=ft.Icons.RESTART_ALT,
                                  on_click=self.reset_inspection))

        self.refresh_progress(update=False)
        return ft.Column(
            [
                ft.Text("Pre-Ride Checklist", size=20, weight=ft.FontWeight.BOLD),
                self.progress_text,
                self.progress_bar,
                ft.ListView(controls=rows, expand=True, spacing=8,
                            padding=ft.Padding.only(bottom=20)),
            ],
            expand=True,
            spacing=6,
        )

    def item_card(self, item):
        item_id = item["id"]
        result = self.results[item_id]
        severity = item["severity"]

        note_field = ft.TextField(
            label="What is wrong? (optional)",
            hint_text="e.g. lever goes all the way to the handle",
            value=result["note"],
            visible=result["status"] == STATUS_FAULT,
            dense=True,
            on_change=lambda e: self.results[item_id].update(note=e.control.value),
        )

        choice = ft.SegmentedButton(
            segments=[
                ft.Segment(value="ok", label=ft.Text("OK"), icon=ft.Icons.CHECK),
                ft.Segment(value="fault", label=ft.Text("Fault"), icon=ft.Icons.CLOSE),
                ft.Segment(value="na", label=ft.Text("N/A")),
            ],
            selected=[result["status"]] if result["status"] else [],
            allow_empty_selection=True,
            show_selected_icon=False,
            on_change=lambda e: self.set_status(item_id, e.control.selected, note_field),
        )

        severity_badge = ft.Container(
            content=ft.Text(SEVERITY_INFO[severity]["label"], size=11, color=ft.Colors.WHITE),
            bgcolor=SEVERITY_COLORS[severity],
            padding=ft.Padding.symmetric(horizontal=8, vertical=2),
            border_radius=10,
        )

        return ft.Card(
            content=ft.Container(
                padding=12,
                content=ft.Column(
                    [
                        ft.Row([ft.Text(item["title"], weight=ft.FontWeight.BOLD, expand=True),
                                severity_badge]),
                        ft.Text(item["how"], size=12, color=ft.Colors.GREY_700),
                        choice,
                        note_field,
                    ],
                    spacing=6,
                ),
            )
        )

    def set_status(self, item_id, selected, note_field):
        status = selected[0] if selected else None
        self.results[item_id]["status"] = status
        note_field.visible = status == STATUS_FAULT
        self.refresh_progress()

    def refresh_progress(self, update=True):
        total = len(CHECKLIST)
        done = count_checked(self.results)
        faults = len(list_faults(self.results))
        self.progress_bar.value = done / total
        self.progress_text.value = f"{done} of {total} checked  |  {faults} fault(s) found"
        if update:
            self.page.update()

    def reset_inspection(self, e=None):
        self.results = new_results()
        self.odometer_value = ""
        self.show_tab(TAB_INSPECT)
        self.snack("Checklist cleared.")

    def finish_inspection(self, e=None):
        missing = unchecked_items(self.results)
        if missing:
            self.snack(f"{len(missing)} item(s) not checked yet, e.g. '{missing[0]}'. "
                       "Mark each one OK, Fault or N/A.")
            return
        record = build_record(self.results, self.odometer_value)
        self.store.add_inspection(record)
        self.results = new_results()
        self.odometer_value = ""
        self.show_tab(TAB_HOME)
        self.show_record_dialog(record, 0)

    # ------------------------------------------------------------------
    # Result / detail dialog (used after saving and from History)
    # ------------------------------------------------------------------
    def show_record_dialog(self, record, index=None):
        verdict = VERDICTS[record["verdict"]]
        color = VERDICT_COLORS[verdict["color"]]

        banner = ft.Container(
            padding=12,
            border_radius=10,
            bgcolor=ft.Colors.with_opacity(0.12, color),
            content=ft.Row(
                [
                    ft.Icon(VERDICT_ICONS[record["verdict"]], color=color, size=36),
                    ft.Column(
                        [
                            ft.Text(verdict["title"], size=17, weight=ft.FontWeight.BOLD,
                                    color=color),
                            ft.Text(verdict["message"], size=13),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                ]
            ),
        )

        details = [
            banner,
            ft.Text(f"Date: {record['date']}"
                    + (f"   |   Odometer: {record['odometer']} km" if record["odometer"] else ""),
                    size=12, color=ft.Colors.GREY_700),
        ]
        if record["faults"]:
            details.append(ft.Text(f"Faults found ({len(record['faults'])})",
                                   weight=ft.FontWeight.BOLD))
            for f in record["faults"]:
                sev = SEVERITY_INFO[f["severity"]]
                details.append(ft.ListTile(
                    leading=ft.Icon(ft.Icons.WARNING_AMBER, color=SEVERITY_COLORS[f["severity"]]),
                    title=ft.Text(f["title"]),
                    subtitle=ft.Text(f"{sev['label']} - {sev['meaning']}"
                                     + (f"\nNote: {f['note']}" if f["note"] else "")),
                    dense=True,
                ))
        else:
            details.append(ft.Text("No faults found. All items OK."))

        def close(e=None):
            self.page.pop_dialog()

        def ask_ai(e=None):
            self.page.pop_dialog()
            self.ai_faults = record["faults"]
            self.ai_faults_label = f"{len(record['faults'])} fault(s) from inspection on {record['date']}"
            self.ai_answer_text = ""
            self.show_tab(TAB_AI)

        def delete(e=None):
            self.page.pop_dialog()
            self.store.delete_inspection(index)
            self.show_tab(self.current_tab)
            self.snack("Inspection deleted.")

        actions = []
        if index is not None:
            actions.append(ft.TextButton(content=ft.Text("Delete", color=ft.Colors.RED_600),
                                         on_click=delete))
        if record["faults"]:
            actions.append(ft.TextButton(content=ft.Text("Ask AI Mechanic"),
                                         icon=ft.Icons.AUTO_AWESOME, on_click=ask_ai))
        actions.append(ft.FilledButton(content=ft.Text("Close"), on_click=close))

        self.page.show_dialog(ft.AlertDialog(
            title=ft.Text("Inspection Result"),
            content=ft.Column(details, tight=True, spacing=8, width=380),
            actions=actions,
            scrollable=True,
        ))

    # ------------------------------------------------------------------
    # 3) HISTORY
    # ------------------------------------------------------------------
    def history_view(self):
        inspections = self.store.inspections
        header = ft.Text("Inspection History", size=20, weight=ft.FontWeight.BOLD)
        if not inspections:
            return ft.Column([
                header,
                ft.Container(height=40),
                ft.Icon(ft.Icons.HISTORY, size=64, color=ft.Colors.GREY_400),
                ft.Text("No saved inspections yet.", color=ft.Colors.GREY_600),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        tiles = []
        for index, record in enumerate(inspections):
            verdict = VERDICTS[record["verdict"]]
            color = VERDICT_COLORS[verdict["color"]]
            tiles.append(ft.Card(content=ft.ListTile(
                leading=ft.Icon(VERDICT_ICONS[record["verdict"]], color=color, size=32),
                title=ft.Text(verdict["title"], weight=ft.FontWeight.BOLD, color=color),
                subtitle=ft.Text(f"{record['date']}  |  {len(record['faults'])} fault(s)"
                                 + (f"  |  {record['odometer']} km" if record["odometer"] else "")),
                on_click=lambda e, r=record, i=index: self.show_record_dialog(r, i),
            )))

        return ft.Column([
            header,
            ft.Text(f"{len(inspections)} saved inspection(s). Tap one to see details.",
                    size=13, color=ft.Colors.GREY_700),
            ft.ListView(controls=tiles, expand=True, spacing=4),
        ], expand=True)

    # ------------------------------------------------------------------
    # 4) AI MECHANIC (Generative AI)
    # ------------------------------------------------------------------
    def ai_view(self):
        settings = self.store.settings
        online = bool(settings.get("api_key"))

        status = ft.Container(
            padding=10,
            border_radius=10,
            bgcolor=ft.Colors.GREEN_50 if online else ft.Colors.AMBER_50,
            content=ft.Row([
                ft.Icon(ft.Icons.AUTO_AWESOME if online else ft.Icons.INFO,
                        color=ft.Colors.GREEN_700 if online else ft.Colors.AMBER_800),
                ft.Text(
                    f"Gemini AI connected ({settings.get('model')})" if online else
                    "Offline mode: built-in tips only. Add a free Gemini API key in "
                    "Settings for smart AI answers.",
                    size=12, expand=True,
                ),
            ]),
        )

        language = ft.SegmentedButton(
            segments=[ft.Segment(value="English", label=ft.Text("English")),
                      ft.Segment(value="Roman Urdu", label=ft.Text("Roman Urdu"))],
            selected=[settings.get("language", "English")],
            on_change=self.change_language,
        )

        self.question_field = ft.TextField(
            label="Describe the problem",
            hint_text="e.g. Bike starts but switches off at signals",
            value=self.ai_question,
            multiline=True,
            min_lines=2,
            max_lines=5,
        )

        if self.ai_faults:
            faults_box = ft.Container(
                padding=ft.Padding.only(left=10, right=4),
                border_radius=10,
                bgcolor=ft.Colors.DEEP_ORANGE_50,
                content=ft.Row([
                    ft.Icon(ft.Icons.WARNING_AMBER, color=ft.Colors.DEEP_ORANGE_700, size=20),
                    ft.Text(f"Including {self.ai_faults_label}", size=12, expand=True),
                    ft.IconButton(icon=ft.Icons.CLOSE, tooltip="Remove",
                                  on_click=self.clear_ai_faults),
                ]),
            )
        else:
            faults_box = ft.OutlinedButton(
                content=ft.Text("Use faults from last inspection"),
                icon=ft.Icons.ASSIGNMENT_TURNED_IN_OUTLINED,
                on_click=self.use_last_inspection,
            )

        self.ask_button = ft.FilledButton(content=ft.Text("Ask AI Mechanic", size=16),
                                          icon=ft.Icons.AUTO_AWESOME, height=50,
                                          on_click=self.ask_ai)
        self.ai_loading = ft.ProgressRing(visible=False, width=26, height=26)
        self.ai_source_text = ft.Text(self.ai_source, size=12, italic=True,
                                      color=ft.Colors.GREY_600)
        self.ai_answer = ft.Markdown(
            value=self.ai_answer_text,
            selectable=True,
            extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
        )
        self.answer_box = ft.Container(
            padding=12,
            border_radius=12,
            bgcolor=ft.Colors.GREY_100,
            visible=bool(self.ai_answer_text),
            content=ft.Column([self.ai_source_text, self.ai_answer], spacing=6),
        )

        return ft.Column(
            [
                ft.Text("AI Mechanic", size=20, weight=ft.FontWeight.BOLD),
                status,
                ft.Text("Answer language", size=12, color=ft.Colors.GREY_700),
                language,
                self.question_field,
                faults_box,
                ft.Row([self.ask_button, self.ai_loading]),
                self.answer_box,
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def change_language(self, e):
        self.store.settings["language"] = e.control.selected[0]
        self.store.save()

    def use_last_inspection(self, e=None):
        self.ai_question = self.question_field.value or ""
        last = self.store.last_inspection()
        if not last:
            self.snack("No saved inspection yet.")
            return
        if not last["faults"]:
            self.snack("Your last inspection had no faults.")
            return
        self.ai_faults = last["faults"]
        self.ai_faults_label = f"{len(last['faults'])} fault(s) from inspection on {last['date']}"
        self.show_tab(TAB_AI)

    def clear_ai_faults(self, e=None):
        self.ai_question = self.question_field.value or ""
        self.ai_faults = []
        self.ai_faults_label = ""
        self.show_tab(TAB_AI)

    def ask_ai(self, e=None):
        question = (self.question_field.value or "").strip()
        if not question and not self.ai_faults:
            self.snack("Type a problem, or use the faults from your last inspection.")
            return
        self.ai_question = question
        self.ask_button.disabled = True
        self.ai_loading.visible = True
        self.answer_box.visible = True
        self.ai_source_text.value = ""
        self.ai_answer.value = "Thinking..."
        self.page.update()
        # Run the network call in the background so the app does not freeze
        self.page.run_thread(self.ai_worker, question, list(self.ai_faults))

    def ai_worker(self, question, faults):
        text, source = get_advice(question, faults, self.store.bike.get("name", ""),
                                  self.store.settings)
        self.ai_answer_text = text
        self.ai_source = ("Answer by Gemini AI" if source == "gemini"
                          else "Answer from built-in offline tips")
        self.ai_answer.value = text
        self.ai_source_text.value = self.ai_source
        self.ask_button.disabled = False
        self.ai_loading.visible = False
        self.page.update()

    # ------------------------------------------------------------------
    # Settings dialog (bike details + Gemini API key)
    # ------------------------------------------------------------------
    def open_settings(self, e=None):
        bike, settings = self.store.bike, self.store.settings
        name = ft.TextField(label="Bike name / model", value=bike.get("name", ""),
                            hint_text="e.g. Honda CD70 2022")
        reg_no = ft.TextField(label="Registration number", value=bike.get("reg_no", ""),
                              hint_text="e.g. LEB-1234")
        api_key = ft.TextField(label="Gemini API key (optional)",
                               value=settings.get("api_key", ""),
                               password=True, can_reveal_password=True)
        model = ft.TextField(label="AI model", value=settings.get("model") or DEFAULT_MODEL)

        def save(e=None):
            bike["name"] = name.value.strip()
            bike["reg_no"] = reg_no.value.strip().upper()
            settings["api_key"] = api_key.value.strip()
            settings["model"] = model.value.strip() or DEFAULT_MODEL
            self.store.save()
            self.page.pop_dialog()
            self.show_tab(self.current_tab)
            self.snack("Settings saved.")

        self.page.show_dialog(ft.AlertDialog(
            title=ft.Text("Bike & AI Settings"),
            content=ft.Column(
                [
                    name,
                    reg_no,
                    ft.Divider(),
                    api_key,
                    model,
                    ft.Text("Free key: aistudio.google.com -> Get API key. "
                            "It is saved only on this device.",
                            size=12, color=ft.Colors.GREY_700),
                ],
                tight=True,
                spacing=10,
                width=380,
            ),
            actions=[
                ft.TextButton(content=ft.Text("Cancel"), on_click=lambda e: self.page.pop_dialog()),
                ft.FilledButton(content=ft.Text("Save"), on_click=save),
            ],
            scrollable=True,
        ))


def main(page: ft.Page):
    MotoCheckApp(page)


if __name__ == "__main__":
    ft.run(main)
