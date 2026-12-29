#include "theme.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <string>

namespace {
double LinearChannel(unsigned char value) {
    const double channel = static_cast<double>(value) / 255.0;
    return channel <= 0.04045 ? channel / 12.92
                              : std::pow((channel + 0.055) / 1.055, 2.4);
}

double Luminance(const wxColour& colour) {
    return 0.2126 * LinearChannel(colour.Red()) +
           0.7152 * LinearChannel(colour.Green()) +
           0.0722 * LinearChannel(colour.Blue());
}

double Contrast(const wxColour& foreground, const wxColour& background) {
    const double a = Luminance(foreground);
    const double b = Luminance(background);
    return (std::max(a, b) + 0.05) / (std::min(a, b) + 0.05);
}

bool Check(const std::string& theme, const std::string& role,
           const wxColour& foreground, const wxColour& background) {
    const double ratio = Contrast(foreground, background);
    if (ratio >= 4.5) return true;
    std::cerr << theme << ": " << role << " contrast is " << ratio << ":1 (minimum 4.5:1)\n";
    return false;
}

bool CheckHighContrastPalette(const std::string& theme,
                              const rbl::wxui::ThemePalette& ui) {
    // High Contrast is deliberately limited to black, white and the accent.
    // Any gray token reintroduces the low-contrast chrome this theme avoids.
    const wxColour black(0, 0, 0);
    const wxColour white(255, 255, 255);
    const std::array<wxColour, 16> tokens = {
        ui.window, ui.surface, ui.surface_alt, ui.editor, ui.output,
        ui.text, ui.muted, ui.accent, ui.accent_text, ui.border, ui.selected,
        ui.caret_line, ui.selection, ui.selection_text, ui.error, ui.warning
    };
    for (const auto& token : tokens) {
        if (token != black && token != white && token != ui.accent) {
            std::cerr << theme << ": non-black/white/accent token ("
                      << static_cast<int>(token.Red()) << ", "
                      << static_cast<int>(token.Green()) << ", "
                      << static_cast<int>(token.Blue()) << ")\n";
            return false;
        }
    }
    return true;
}

bool CheckSurfaceSeparation(const std::string& theme,
                            const wxColour& surface,
                            const wxColour& editor,
                            const wxColour& border) {
    if (theme == "High Contrast") {
        // High Contrast has no gray fills; panels are separated by the white border/sash.
        if (Contrast(border, surface) >= 4.5 && Contrast(border, editor) >= 4.5)
            return true;
        std::cerr << theme << ": border/surface separation is too low\n";
        return false;
    }
    // Keep the code canvas visually distinct; this is a design floor, not WCAG text contrast.
    constexpr double minimum = 1.10;
    const double ratio = Contrast(surface, editor);
    if (ratio >= minimum) return true;
    std::cerr << theme << ": editor/panel separation is " << ratio
              << ":1 (minimum " << minimum << ":1)\n";
    return false;
}
}

int main() {
    constexpr std::array<const char*, 5> names = {
        "RBL Dark", "RBL Light", "Nord", "Monokai", "High Contrast"
    };
    bool passed = true;
    for (const char* name : names) {
        const wxString key = wxString::FromUTF8(name);
        const auto ui = rbl::wxui::PaletteForTheme(key);
        const auto editor = rbl::wxui::ColorSchemeForName(key);
        passed &= CheckSurfaceSeparation(name, ui.surface, ui.editor, ui.border);
        if (std::string(name) == "High Contrast")
            passed &= CheckHighContrastPalette(name, ui);
        passed &= Check(name, "text/surface", ui.text, ui.surface);
        passed &= Check(name, "text/window", ui.text, ui.window);
        passed &= Check(name, "text/surface_alt", ui.text, ui.surface_alt);
        passed &= Check(name, "text/selected", ui.text, ui.selected);
        passed &= Check(name, "text/editor", ui.text, ui.editor);
        passed &= Check(name, "text/output", ui.text, ui.output);
        passed &= Check(name, "muted/surface", ui.muted, ui.surface);
        passed &= Check(name, "muted/window", ui.muted, ui.window);
        passed &= Check(name, "muted/surface_alt", ui.muted, ui.surface_alt);
        passed &= Check(name, "muted/selected", ui.muted, ui.selected);
        passed &= Check(name, "accent text/accent", ui.accent_text, ui.accent);
        passed &= Check(name, "selection text/selection", ui.selection_text, ui.selection);
        passed &= Check(name, "error/output", ui.error, ui.output);
        passed &= Check(name, "warning/output", ui.warning, ui.output);
        passed &= Check(name, "syntax keyword", editor.keyword, ui.editor);
        passed &= Check(name, "syntax string", editor.string, ui.editor);
        passed &= Check(name, "syntax comment", editor.comment, ui.editor);
        passed &= Check(name, "syntax number", editor.number, ui.editor);
        passed &= Check(name, "syntax function", editor.function, ui.editor);
        passed &= Check(name, "syntax boolean", editor.boolean, ui.editor);
        passed &= Check(name, "syntax operator", editor.op, ui.editor);
    }
    if (!passed) return 1;
    std::cout << "5 UI themes and editor schemes pass WCAG AA text contrast checks.\n";
    return 0;
}
