#pragma once

#include <cstddef>
#include <string_view>
#include <vector>

namespace rbl::wxui {

struct BlockGuide {
    int open_line{};
    int close_line{};
};

// Finds multi-line delimiter pairs outside strings and comments. Guides follow
// the opener's indentation column, so a block opened at column 4 draws its
// guide at column 4 regardless of how deeply its body is indented.
inline std::vector<BlockGuide> ComputeBlockGuides(std::string_view text) {
    std::vector<BlockGuide> guides;
    struct Opener {
        char kind;
        int line;
    };
    std::vector<Opener> stack;
    int line = 0;
    bool in_triple = false;
    const std::size_t size = text.size();
    std::size_t i = 0;
    while (i < size) {
        const char ch = text[i];
        if (in_triple) {
            if (ch == '\n') {
                ++line;
                ++i;
            } else if (ch == '\\') {
                ++i;
                if (i < size) {
                    if (text[i] == '\n') ++line;
                    ++i;
                }
            } else if (ch == '"' && i + 2 < size && text[i + 1] == '"' && text[i + 2] == '"') {
                in_triple = false;
                i += 3;
            } else {
                ++i;
            }
            continue;
        }
        if (ch == '\n') {
            ++line;
            ++i;
            continue;
        }
        if (ch == '#' || (ch == '/' && i + 1 < size && text[i + 1] == '/')) {
            while (i < size && text[i] != '\n') ++i;
            continue;
        }
        if (ch == '"' || (ch == 'f' && i + 1 < size && text[i + 1] == '"')) {
            const std::size_t quote = ch == 'f' ? i + 1 : i;
            if (quote + 2 < size && text[quote + 1] == '"' && text[quote + 2] == '"') {
                in_triple = true;
                i = quote + 3;
                continue;
            }
            i = quote + 1;
            while (i < size) {
                if (text[i] == '\n') break;
                if (text[i] == '\\') {
                    ++i;
                    if (i < size && text[i] != '\n') ++i;
                    continue;
                }
                if (text[i] == '"') {
                    ++i;
                    break;
                }
                ++i;
            }
            continue;
        }
        if (ch == '(' || ch == '[' || ch == '{') {
            stack.push_back({ch, line});
            ++i;
            continue;
        }
        if (ch == ')' || ch == ']' || ch == '}') {
            const char want = ch == ')' ? '(' : (ch == ']' ? '[' : '{');
            std::size_t match = stack.size();
            while (match > 0 && stack[match - 1].kind != want) --match;
            if (match > 0) {
                const int openLine = stack[match - 1].line;
                stack.resize(match - 1);
                if (openLine < line) guides.push_back({openLine, line});
            }
            ++i;
            continue;
        }
        ++i;
    }
    return guides;
}

} // namespace rbl::wxui
