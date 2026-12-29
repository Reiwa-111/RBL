from pathlib import Path


source = Path(__file__).resolve().parents[1] / "src" / "main_frame.cpp"
text = source.read_text(encoding="utf-8")
app_source = Path(__file__).resolve().parents[1] / "src" / "main.cpp"
app_text = app_source.read_text(encoding="utf-8")
icon_script = Path(__file__).resolve().parents[2] / ".." / "tools" / "generate_app_icon.ps1"
icon_script_text = icon_script.read_text(encoding="utf-8")

checks = {
    "compact tab height survives DPI changes": "SetTabCtrlHeight(FromDIP(compact_mode_ ? 30 : 34))" in text,
    "editor tabs always reserve and show a close button": "wxAUI_NB_CLOSE_ON_ALL_TABS" in text and "wxAUI_NB_MIDDLE_CLICK_CLOSE" in text and "closeButtonState & ~wxAUI_BUTTON_STATE_HIDDEN" in text and "buttonState &= ~wxAUI_BUTTON_STATE_HIDDEN" in text and "Render the close glyph here" in text and "outButtonRect->IsEmpty()" in text,
    "tab measurement reserves close-button width for every page": "wxSize GetTabSize(" in text and "showCloseButton ? closeButtonState & ~wxAUI_BUTTON_STATE_HIDDEN" in text,
    "tab close hit target avoids the following tab overlap": "outButtonRect->Offset(-(wnd ? wnd->FromDIP(10) : 10), 0)" in text,
    "editor and output notebooks use flat borderless frames": text.count("wxBORDER_NONE") >= 5,
    "tab art paints flat theme surfaces over native bevels": "Paint over the stock bevel/gradient" in text and "dc.DrawRectangle(paintRect)" in text,
    "stock tab painting is clipped to the tab slot before recoloring": "wxAuiSimpleTabArt::GetTabSize(dc, wnd, page.caption," in text and "dc.SetClippingRegion(slotRect);\n        wxAuiSimpleTabArt::DrawTab(" in text,
    "dock sash and pane borders use flat theme drawing": "class FlatDockArt final" in text and "void DrawSash(" in text and "dc.DrawRectangle(rect)" in text and "SetArtProvider(new FlatDockArt(palette))" in text,
    "close buttons ignore AUI's transient hidden state": "buttonState &= ~wxAUI_BUTTON_STATE_HIDDEN" in text,
    "packaged ICO handlers are initialized before frame creation": "wxInitAllImageHandlers();" in app_text and "#include <wx/image.h>" in app_text,
    "application icon generator emits multiple crisp PNG sizes and ICO": "@(16, 24, 32, 48, 64, 128, 256)" in icon_script_text and "rblstudio.ico" in icon_script_text,
    "tab labels use theme foreground rather than system text": "dc.SetTextForeground(page.active ? palette_.text : palette_.muted)" in text,
    "tab close glyph is drawn with theme colors": "dc.DrawLine(left, top, right, bottom)" in text and "palette_.muted" in text,
    "output and settings use the shared flat AUI tab art": "output_tabs_ = new wxAuiNotebook" in text and "new wxAuiNotebook(&dialog" in text and "SetArtProvider(new ThemeTabArt" in text,
    "dock panes disable gradients and 3D pane borders": "wxAUI_DOCKART_GRADIENT_TYPE, wxAUI_GRADIENT_NONE" in text and "wxAUI_DOCKART_PANE_BORDER_SIZE, 0" in text,
    "project tree uses readable spacing outside compact mode": "SetSpacing(FromDIP(compact_mode_ ? 2 : 5))" in text and "wxFontInfo(compact_mode_ ? 8 : 10)" in text,
    "compact toolbar margins survive DPI changes": "FromDIP(compact_mode_ ? 7 : 12)" in text,
    "compact toolbar icon size survives asset rebuild": "compact_mode_ ? 16 : 20" in text,
    "diagnostic severity uses semantic theme tokens": "diagnostic.is_error ? palette.error : palette.warning" in text,
    "existing diagnostics recolor when theme changes": "problems_->GetItemText(row, 3).CmpNoCase(\"error\")" in text,
    "console font follows compact density": "wxFontInfo(compact_mode_ ? 8 : 9).Family(wxFONTFAMILY_TELETYPE)" in text,
    "console wraps and hides its scrollbar while text fits": "wxTE_MULTILINE | wxTE_RICH2 | wxTE_NOHIDESEL | wxBORDER_NONE" in text and "wxHSCROLL" not in text and "ES_DISABLENOSCROLL" in text,
    "bottom output dock defaults to a compact height": "BestSize(FromDIP(wxSize(-1, 96)))" in text,
    "status pane hides its caption so no empty band is reserved": 'Name("status-pane").Bottom().Row(0)' in text and ".CaptionVisible(false)" in text and text.count(".CaptionVisible(false)") >= 2,
    "stale saved perspectives are sanitized for the compact bottom dock": "SanitizeAuiPerspective" in text and '"AUI/LayoutRevision"' in text and "reset_layout" in text,
    "line-number gutter uses a separate theme surface in setup and theme changes": text.count("StyleSetBackground(wxSTC_STYLE_LINENUMBER, palette.surface_alt)") == 2,
    "gutter fold margin shares the line-number surface": text.count("SetFoldMarginColour(true, palette.surface_alt)") == 3 and text.count("SetFoldMarginHiColour(true, palette.surface_alt)") == 3,
    "editor scrollbars are themed at creation and on theme changes": text.count("::SetWindowTheme(editor->GetHWND(), palette.name == \"RBL Light\" ? L\"\" : L\"DarkMode_Explorer\", nullptr)") == 2,
    "block indentation guides replace native dotted guides": text.count("SetIndentationGuides(wxSTC_IV_NONE)") == 2 and "wxSTC_IV_LOOKBOTH" not in text and "DrawBlockGuides(editor);" in text and "rbl_editor->PaintBase(event)" in text and "BlendColour(palette.border, palette.muted, 0.25)" in text and text.count("new RblEditor(") == 3,
    "native title bar follows the active palette": "ApplyNativeTitleBar(this, palette);" in text and "DWMWA_USE_IMMERSIVE_DARK_MODE" in text and "DWMWA_CAPTION_COLOR" in text and "DWMWA_BORDER_COLOR" in text,
    "native title bar themes dialog size gripper dark": "FindWindowExW(hwnd, nullptr, L\"ScrollBar\", nullptr)" in text and "SetWindowTheme(grip, L\"DarkMode_Explorer\", nullptr)" in text,
    "notebooks replace stock dock art at creation and on theme changes": "void ApplyNotebookDockArt(wxAuiNotebook& notebook" in text and text.count("ApplyNotebookDockArt(*notebook_, palette)") == 2 and text.count("ApplyNotebookDockArt(*output_tabs_, palette)") == 2 and text.count("ApplyNotebookDockArt(*pages, dialog_palette)") == 2 and "notebook.GetAuiManager()" in text,
    "output containers follow theme changes": "output_panel->SetBackgroundColour(palette.surface)" in text and "console_panel->SetBackgroundColour(palette.surface)" in text,
    "settings group boxes use owner-drawn palette frames": "class ThemedGroup final : public wxPanel" in text and text.count("new ThemedGroup(") == 6 and "appearance_group_panel->SetSizer(appearance_group)" in text,
    "settings theme preview clears stale background on theme switch": "const auto palette = rbl::wxui::PaletteForTheme(theme->GetStringSelection());\n        dc.SetBackground(wxBrush(palette.surface));\n        dc.Clear();" in text,
    "settings dialog inherits active theme": "apply_dialog_theme(apply_dialog_theme, child)" in text,
    "non-Windows toolchain page is disabled and labeled": "#ifndef __WXMSW__\n    toolchain_page->Enable(false);\n    pages->SetPageText(3, \"Toolchain (Windows only)\");" in text,
    "result message columns adapt to available width": "fit_result_column" in text and "GetClientSize().GetWidth()" in text,
    "Run menu precedes View menu": text.find('menu_bar->Append(run, "&Run")') < text.find('menu_bar->Append(view, "&View")'),
    "toolbar actions reflect backend and editor availability": "toolbar_->EnableTool(ID_Run, task_running_ ? true : can_compile)" in text and "run_tool_showing_stop_" in text,
    "toolbar state updates on editor changes and worker polling": "UpdateToolbarState();" in text and "void MainFrame::OnPageChanged" in text,
    "Quick Open dialog inherits active palette": "style_quick_open(style_quick_open, child)" in text,
    "Command Palette dialog inherits active palette": "style_palette_dialog(style_palette_dialog, child)" in text,
    "toolbar icons share RBL colors and custom glyphs": "wxBitmap MakeToolbarPlaceholder" in text and "void DrawToolbarGlyph(wxGraphicsContext& gc" in text and "wxGraphicsContext::CreateFromUnknownDC(dc)" in text and "glyph_id == ID_Stop ? palette_.error" in text and "(glyph_id == ID_Run || navigation_action) ? palette_.accent" in text and "case ID_QuickOpen:" in text and 'toolbar_->SetToolLabel(ID_Run, task_running_ ? "Stop" : "Run")' in text,
    "settings persist editor behavior and backend paths": all(key in text for key in (
        '"Editor/InsertSpaces"', '"Editor/ShowWhitespace"', '"Editor/HighlightLine"',
        '"Editor/ClearConsole"', '"Editor/AutoCheckDelayMs"',
        '"Setup/WorkerPath"', '"Setup/PythonPath"',
        "SetUseTabs(!editor_insert_spaces_)",
        "editor_show_whitespace_ ?\n        wxSTC_WS_VISIBLEALWAYS : wxSTC_WS_INVISIBLE",
        "SetCaretLineVisible(editor_highlight_line_)",
        "auto_check_timer_.StartOnce(editor_auto_check_delay_ms_)",
        "manager_.GetPane(\"project-pane\").Show(show_project->GetValue())",
    )),
    "initial frame is clamped to available work area": "ClampFrameToWorkArea(this, GetSize())" in text,
    "wheel scrolling follows the pointer over in-app lists": "int FilterEvent(wxEvent& event) override" in app_text and "wxFindWindowAtPoint(wxGetMousePosition())" in app_text and "WM_MOUSEWHEEL" in app_text and "wxTreeCtrl" in app_text and "wxListCtrl" in app_text and "wxListBox" in app_text,
}

for label, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {label}")

failed = [label for label, passed in checks.items() if not passed]
if failed:
    raise SystemExit(f"Visual consistency static acceptance failed: {', '.join(failed)}")
print(f"Visual consistency static acceptance: {len(checks)}/{len(checks)} PASS")
