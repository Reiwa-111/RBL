#include "block_guides.hpp"

#include <iostream>
#include <string>
#include <vector>

namespace {

int failures = 0;

void Expect(bool condition, const std::string& label) {
    if (condition) return;
    std::cerr << "FAIL: " << label << '\n';
    ++failures;
}

bool HasGuide(const std::vector<rbl::wxui::BlockGuide>& guides, int open, int close) {
    for (const auto& guide : guides) {
        if (guide.open_line == open && guide.close_line == close) return true;
    }
    return false;
}

void ExpectGuideSet(const std::vector<rbl::wxui::BlockGuide>& guides,
                    std::initializer_list<std::pair<int, int>> expected,
                    const std::string& label) {
    Expect(guides.size() == expected.size(), label + " count");
    for (const auto& [open, close] : expected) {
        Expect(HasGuide(guides, open, close), label + " pair " + std::to_string(open) + "-" +
            std::to_string(close));
    }
}

} // namespace

int main() {
    using rbl::wxui::ComputeBlockGuides;

    const std::string nested =
        "func main() (\n"
        "    set a = 10\n"
        "    \n"
        "    if (a > 5) (\n"
        "        print(\"big\")\n"
        "        \n"
        "        print(\"still\")\n"
        "    )\n"
        "    print(a)\n"
        ")\n";
    ExpectGuideSet(ComputeBlockGuides(nested), {{0, 9}, {3, 7}}, "nested blocks");

    const std::string chain =
        "func main() (\n"
        "    if (x > 2) (\n"
        "        print(\"greater\")\n"
        "    ) elif (ready()) (\n"
        "        print(\"ready\")\n"
        "    ) else (\n"
        "        print(\"other\")\n"
        "    )\n"
        ")\n";
    ExpectGuideSet(ComputeBlockGuides(chain), {{0, 8}, {1, 3}, {3, 5}, {5, 7}}, "elif chain");

    const std::string literals =
        "# func ignored() (\n"
        "// if (ignored) (\n"
        "set one = \"func ignored() (\"\n"
        "set two = \"(\"\n"
        "set three = \"\"\"\n"
        "ignored (\n"
        ")\n"
        "\"\"\"\n"
        "func main() (\n"
        "    print(\")\")\n"
        ")\n";
    ExpectGuideSet(ComputeBlockGuides(literals), {{8, 10}}, "strings and comments");

    Expect(ComputeBlockGuides("set pair = foo(1, 2)\n").empty(), "single-line pair ignored");

    const std::string malformed =
        ")\n"
        "func main() (\n"
        "    print(1)\n"
        ")\n";
    ExpectGuideSet(ComputeBlockGuides(malformed), {{1, 3}}, "stray closer ignored");

    const std::string crlf = "func main() (\r\n    set a = 1\r\n)\r\n";
    ExpectGuideSet(ComputeBlockGuides(crlf), {{0, 2}}, "CRLF lines");

    const std::string brackets = "set xs = [\n    1,\n    2,\n]\n";
    ExpectGuideSet(ComputeBlockGuides(brackets), {{0, 3}}, "bracket block");

    const std::string prefixed = "set s = f\"(\"\nfunc main() (\n    print(1)\n)\n";
    ExpectGuideSet(ComputeBlockGuides(prefixed), {{1, 3}}, "f-string prefix");

    if (failures != 0) {
        std::cerr << failures << " block guide checks failed\n";
        return 1;
    }
    std::cout << "block guide checks: PASS\n";
    return 0;
}
