"""Contract tests for schema fixtures and sanitized example records."""

import csv
import json
import unittest
from pathlib import Path
from typing import cast

from jsonschema import Draft202012Validator

REPOSITORY_ROOT = Path(__file__).parents[1]
SCHEMA_DIRECTORY = REPOSITORY_ROOT / "schemas"
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "tests" / "schema-examples"
EXAMPLE_DIRECTORY = REPOSITORY_ROOT / "example"
EXAMPLE_ASSET_DIRECTORY = EXAMPLE_DIRECTORY / "assets"
CHAIN_STAGE_NAMES = ("evidence", "reason", "mechanisms", "outcome", "response")


def load_json_file(json_path: Path) -> dict[str, object]:
    """Load one JSON object from a UTF-8 file."""
    return cast(dict[str, object], json.loads(json_path.read_text(encoding="utf-8")))


def load_jsonl_file(jsonl_path: Path) -> list[dict[str, object]]:
    """Load non-empty JSONL records from a UTF-8 file."""
    return [
        cast(dict[str, object], json.loads(line))
        for line in jsonl_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def load_csv_file(csv_path: Path) -> list[dict[str, str | None]]:
    """Load data rows from a UTF-8 CSV file."""
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def build_validator(schema_name: str) -> Draft202012Validator:
    """Build a Draft 2020-12 validator after checking its schema."""
    schema_document = load_json_file(SCHEMA_DIRECTORY / schema_name)
    Draft202012Validator.check_schema(schema_document)
    return Draft202012Validator(schema_document)


class SchemaContractTest(unittest.TestCase):
    """Verify fixture failures and example-record coverage exactly."""

    @classmethod
    def setUpClass(cls) -> None:
        """Load the two repository schema contracts once for this test class."""
        cls.lineage_validator = build_validator("lineage-record.schema.json")
        cls.proposal_validator = build_validator("proposal-record.schema.json")

    def assert_document_is_valid(
        self,
        validator: Draft202012Validator,
        document: dict[str, object],
    ) -> None:
        """Assert that a document has no validation errors."""
        validation_errors = list(validator.iter_errors(document))
        self.assertEqual(validation_errors, [])

    def test_lineage_valid_fixture_matches_schema(self) -> None:
        """The valid lineage fixture must satisfy the current contract."""
        fixture = load_json_file(FIXTURE_DIRECTORY / "lineage-valid.json")

        self.assert_document_is_valid(self.lineage_validator, fixture)

    def test_lineage_invalid_fixture_has_only_expected_relation_error(self) -> None:
        """The invalid lineage fixture must fail only at its relation value."""
        fixture = load_json_file(FIXTURE_DIRECTORY / "lineage-invalid.json")

        validation_errors = list(self.lineage_validator.iter_errors(fixture))

        self.assertEqual(len(validation_errors), 1)
        validation_error = validation_errors[0]
        self.assertEqual(tuple(validation_error.absolute_path), ("relation",))
        self.assertEqual(validation_error.validator, "enum")
        self.assertEqual(validation_error.instance, "inspired_by")

    def test_proposal_valid_fixture_matches_schema(self) -> None:
        """The valid proposal fixture must satisfy the current contract."""
        fixture = load_json_file(FIXTURE_DIRECTORY / "proposal-valid.json")

        self.assert_document_is_valid(self.proposal_validator, fixture)

    def test_proposal_invalid_fixture_has_only_expected_evidence_error(self) -> None:
        """The invalid proposal fixture must fail only at observed evidence."""
        fixture = load_json_file(FIXTURE_DIRECTORY / "proposal-invalid.json")

        validation_errors = list(self.proposal_validator.iter_errors(fixture))

        self.assertEqual(len(validation_errors), 1)
        validation_error = validation_errors[0]
        self.assertEqual(
            tuple(validation_error.absolute_path),
            ("chain", "evidence", 0, "evidence"),
        )
        self.assertEqual(validation_error.validator, "minItems")
        self.assertEqual(validation_error.instance, [])

    def test_example_lineage_records_match_schema_and_edge_csv(self) -> None:
        """Every lineage record must validate and map to one edge CSV row."""
        records = load_jsonl_file(EXAMPLE_ASSET_DIRECTORY / "lineage-records.jsonl")
        edge_rows = load_csv_file(EXAMPLE_ASSET_DIRECTORY / "lineage-edges.csv")

        for line_number, record in enumerate(records, start=1):
            with self.subTest(line_number=line_number):
                self.assert_document_is_valid(self.lineage_validator, record)

        record_keys = [
            (
                record["run"],
                record["source"],
                record["target"],
                record["relation"],
                record["confidence"],
            )
            for record in records
        ]
        edge_keys = [
            (
                edge_row["run"],
                edge_row["source"],
                edge_row["target"],
                edge_row["relation"],
                edge_row["confidence"],
            )
            for edge_row in edge_rows
        ]
        self.assertEqual(record_keys, edge_keys)

    def test_example_proposal_records_match_schema_and_csv(self) -> None:
        """Every proposal record must validate and map to one proposal CSV row."""
        records = load_jsonl_file(EXAMPLE_ASSET_DIRECTORY / "proposal-records.jsonl")
        proposal_rows = load_csv_file(EXAMPLE_ASSET_DIRECTORY / "proposal-chains.csv")

        for line_number, record in enumerate(records, start=1):
            with self.subTest(line_number=line_number):
                self.assert_document_is_valid(self.proposal_validator, record)
                candidate = cast(dict[str, object], record["candidate"])
                artifact_paths = cast(list[str], candidate["artifact_paths"])
                self.assertTrue(
                    all((REPOSITORY_ROOT / path).is_file() for path in artifact_paths)
                )
                chain = cast(dict[str, object], record["chain"])
                for stage_name in CHAIN_STAGE_NAMES:
                    assertions = cast(list[dict[str, object]], chain[stage_name])
                    for assertion in assertions:
                        evidence_references = cast(
                            list[dict[str, object]], assertion["evidence"]
                        )
                        if assertion["status"] == "not_identifiable":
                            self.assertEqual(evidence_references, [])
                            continue
                        self.assertEqual(len(evidence_references), 1)
                        evidence_path = cast(
                            str, evidence_references[0]["artifact_path"]
                        )
                        self.assertTrue((REPOSITORY_ROOT / evidence_path).is_file())

        record_keys = []
        for record in records:
            candidate = cast(dict[str, object], record["candidate"])
            record_keys.append(
                (
                    record["run"],
                    candidate["local_id"],
                    str(record["iteration"]),
                    record["causal_support"],
                )
            )
        proposal_keys = [
            (
                proposal_row["run"],
                proposal_row["candidate"],
                proposal_row["iteration"],
                proposal_row["causal_support"],
            )
            for proposal_row in proposal_rows
        ]
        self.assertEqual(record_keys, proposal_keys)

    def test_example_reports_share_candidate_coordinates(self) -> None:
        """All analysis stages must reuse one candidate identity and coordinate map."""
        performance_rows = load_csv_file(
            EXAMPLE_ASSET_DIRECTORY / "performance-points.csv"
        )
        lineage_rows = load_csv_file(EXAMPLE_ASSET_DIRECTORY / "lineage-nodes.csv")
        proposal_rows = load_csv_file(EXAMPLE_ASSET_DIRECTORY / "proposal-chains.csv")

        lineage_coordinates = {
            (row["run"], row["candidate"]): row["iteration"] for row in lineage_rows
        }
        performance_coordinates = {
            (row["run"], row["candidate"]): row["iteration"] for row in performance_rows
        }
        proposal_coordinates = {
            (row["run"], row["candidate"]): row["iteration"] for row in proposal_rows
        }

        self.assertEqual(performance_coordinates, lineage_coordinates)
        self.assertEqual(
            proposal_coordinates,
            {
                candidate_key: lineage_coordinates[candidate_key]
                for candidate_key in proposal_coordinates
            },
        )
        valid_performance = {
            (row["run"], row["candidate"]): float(cast(str, row["performance"]))
            for row in performance_rows
            if row["status"] == "valid"
        }
        lineage_metrics = {
            (row["run"], row["candidate"]): float(cast(str, row["primary_metric"]))
            for row in lineage_rows
            if row["primary_metric"]
        }
        self.assertEqual(valid_performance, lineage_metrics)


if __name__ == "__main__":
    unittest.main()
