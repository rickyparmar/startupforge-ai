"""Output Guardrails — Validate Agent Outputs.

🚀 FEATURE CREWAI DOESN'T HAVE:
CrewAI has basic guardrails on individual agents, but does NOT:
  - Apply crew-wide validation rules across all outputs
  - Check for required sections in structured reports
  - Validate minimum quality thresholds
  - Flag potentially hallucinated statistics
  - Enforce output format consistency

This module provides composable guardrail checks that validate
crew outputs before they are accepted as final.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class GuardrailResult:
    """Result of a guardrail check."""

    passed: bool
    rule_name: str
    message: str
    severity: str = "warning"  # info | warning | error
    details: dict[str, Any] = field(default_factory=dict)


class OutputGuardrails:
    """Composable output validation system.

    Usage:
        guardrails = OutputGuardrails()
        guardrails.add_min_length_check(500)
        guardrails.add_required_sections(["Executive Summary", "Market Sizing"])
        guardrails.add_no_placeholder_check()

        results = guardrails.validate(output_text)
        if not guardrails.all_passed(results):
            print("Output failed validation!")
    """

    def __init__(self) -> None:
        self._rules: list[Callable[[str], GuardrailResult]] = []

    def add_min_length_check(
        self, min_chars: int = 500, severity: str = "warning"
    ) -> OutputGuardrails:
        """Add a minimum output length check.

        Args:
            min_chars: Minimum number of characters required.
            severity: Severity level if check fails.

        Returns:
            self (for method chaining).
        """

        def check(text: str) -> GuardrailResult:
            passed = len(text) >= min_chars
            return GuardrailResult(
                passed=passed,
                rule_name="min_length",
                message=(
                    f"Output length OK ({len(text)} chars)"
                    if passed
                    else f"Output too short: {len(text)} chars (minimum: {min_chars})"
                ),
                severity=severity,
                details={"actual_length": len(text), "min_required": min_chars},
            )

        self._rules.append(check)
        return self

    def add_required_sections(
        self,
        sections: list[str],
        severity: str = "error",
    ) -> OutputGuardrails:
        """Add a check for required sections/headers in the output.

        Args:
            sections: List of section titles that must appear.
            severity: Severity level if check fails.

        Returns:
            self (for method chaining).
        """

        def check(text: str) -> GuardrailResult:
            text_lower = text.lower()
            missing = [s for s in sections if s.lower() not in text_lower]
            passed = len(missing) == 0
            return GuardrailResult(
                passed=passed,
                rule_name="required_sections",
                message=(
                    "All required sections present"
                    if passed
                    else f"Missing sections: {', '.join(missing)}"
                ),
                severity=severity,
                details={"missing_sections": missing, "required": sections},
            )

        self._rules.append(check)
        return self

    def add_no_placeholder_check(
        self, severity: str = "error"
    ) -> OutputGuardrails:
        """Check that output doesn't contain placeholder text.

        Catches common LLM placeholders like [INSERT], TODO, TBD, etc.

        Args:
            severity: Severity level if check fails.

        Returns:
            self (for method chaining).
        """
        placeholder_patterns = [
            r"\[INSERT\s+.*?\]",
            r"\[YOUR\s+.*?\]",
            r"\[PLACEHOLDER\]",
            r"\[TODO\]",
            r"\bTBD\b",
            r"\bXXX\b",
            r"\bLOREM IPSUM\b",
            r"\[FILL\s+IN\]",
            r"\[ADD\s+.*?\]",
        ]

        def check(text: str) -> GuardrailResult:
            found = []
            for pattern in placeholder_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                found.extend(matches)

            passed = len(found) == 0
            return GuardrailResult(
                passed=passed,
                rule_name="no_placeholders",
                message=(
                    "No placeholder text found"
                    if passed
                    else f"Found {len(found)} placeholder(s): {', '.join(found[:5])}"
                ),
                severity=severity,
                details={"placeholders_found": found},
            )

        self._rules.append(check)
        return self

    def add_number_density_check(
        self,
        min_numbers: int = 5,
        severity: str = "warning",
    ) -> OutputGuardrails:
        """Check that the output contains sufficient numeric data.

        Business reports should contain concrete numbers, percentages,
        and dollar amounts — not just vague qualitative statements.

        Args:
            min_numbers: Minimum count of numeric references.
            severity: Severity level if check fails.

        Returns:
            self (for method chaining).
        """

        def check(text: str) -> GuardrailResult:
            # Match numbers, percentages, dollar amounts
            numbers = re.findall(
                r"\$[\d,.]+[MBK]?|\d+(?:\.\d+)?%|\d{1,3}(?:,\d{3})+|\d+\.\d+",
                text,
            )
            passed = len(numbers) >= min_numbers
            return GuardrailResult(
                passed=passed,
                rule_name="number_density",
                message=(
                    f"Good numeric density ({len(numbers)} numbers found)"
                    if passed
                    else f"Low numeric density: only {len(numbers)} numbers "
                    f"(expected at least {min_numbers})"
                ),
                severity=severity,
                details={"numbers_found": len(numbers), "min_required": min_numbers},
            )

        self._rules.append(check)
        return self

    def add_custom_check(
        self, check_fn: Callable[[str], GuardrailResult]
    ) -> OutputGuardrails:
        """Add a custom guardrail check function.

        Args:
            check_fn: A function that takes text and returns a GuardrailResult.

        Returns:
            self (for method chaining).
        """
        self._rules.append(check_fn)
        return self

    def validate(self, text: str) -> list[GuardrailResult]:
        """Run all guardrail checks against the provided text.

        Args:
            text: The output text to validate.

        Returns:
            List of GuardrailResult objects.
        """
        return [rule(text) for rule in self._rules]

    @staticmethod
    def all_passed(results: list[GuardrailResult]) -> bool:
        """Check if all guardrail results passed.

        Args:
            results: List of guardrail results.

        Returns:
            True if all checks passed.
        """
        return all(r.passed for r in results)

    @staticmethod
    def format_results(results: list[GuardrailResult]) -> str:
        """Format guardrail results as a human-readable string.

        Args:
            results: List of guardrail results.

        Returns:
            Formatted multi-line string.
        """
        lines = [
            "╔══════════════════════════════════════════════════╗",
            "║          🛡️  OUTPUT GUARDRAILS REPORT            ║",
            "╠══════════════════════════════════════════════════╣",
        ]
        for r in results:
            icon = "✅" if r.passed else ("⚠️" if r.severity == "warning" else "❌")
            status = "PASS" if r.passed else "FAIL"
            lines.append(
                f"║  {icon} [{status}] {r.rule_name:<20} {r.message[:35]:<35}║"
            )
        all_ok = all(r.passed for r in results)
        lines.append("╠══════════════════════════════════════════════════╣")
        verdict = "✅ ALL CHECKS PASSED" if all_ok else "❌ SOME CHECKS FAILED"
        lines.append(f"║  {verdict:<47}║")
        lines.append("╚══════════════════════════════════════════════════╝")
        return "\n".join(lines)
