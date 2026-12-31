
from pathlib import Path
from bs4 import BeautifulSoup
from database.json_handler import save_results_to_json


def load_html_report(file_path):
    """
    Read an HTML regression report and extract test case information.
    """

    # Read the HTML file
    html_content = Path(file_path).read_text(encoding="utf-8")

    # Parse HTML content
    soup = BeautifulSoup(html_content, "html.parser")

    # Find the test results table
    table = soup.find("table")

    if table is None:
        raise ValueError("No test results table found in the HTML report.")

    # Extract table rows
    rows = table.find_all("tr")

    test_results = []

    # Skip the header row
    for row in rows[1:]:

        columns = row.find_all("td")

        if len(columns) < 4:
            continue

        test_case = {
            "test_case_id": columns[0].get_text(strip=True),
            "description": columns[1].get_text(strip=True),
            "result": columns[2].get_text(strip=True).upper(),
            "failure_details": columns[3].get_text(strip=True)
        }

        test_results.append(test_case)

    return test_results





def calculate_statistics(test_results):

    total = len(test_results)

    passed = sum(
        1 for test in test_results
        if test["result"] == "PASS"
    )

    failed = sum(
        1 for test in test_results
        if test["result"] == "FAIL"
    )

    pass_percentage = (passed / total * 100) if total else 0
    fail_percentage = (failed / total * 100) if total else 0

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_percentage": round(pass_percentage, 2),
        "fail_percentage": round(fail_percentage, 2)
    }


def validate_test_results(test_results):

    seen_test_cases = {}
    duplicate_test_cases = []

    for test in test_results:

        test_id = test["test_case_id"]

        if test_id in seen_test_cases:

            duplicate_test_cases.append({
                "test_case_id": test_id,
                "first_report": seen_test_cases[test_id],
                "duplicate_report": test["report_name"]
            })

        else:
            seen_test_cases[test_id] = test["report_name"]

    return duplicate_test_cases




def load_multiple_reports(folder_path, build_id):

    from pathlib import Path

    folder = Path(folder_path)

    all_results = []

    # Find all HTML reports in the folder
    report_files = list(folder.glob("*.html"))

    for report_file in report_files:

        print(f"Processing: {report_file.name}")

        # Extract test results from individual report
        results = load_html_report(report_file)

        # Add report-level metadata
        for test in results:
            test["build_id"] = build_id
            test["test_unit"] = report_file.stem
            test["report_name"] = report_file.name

        all_results.extend(results)

    return all_results




if __name__ == "__main__":

    folder_path = "data/raw/Build_101"

    all_results = load_multiple_reports(
        folder_path,
        build_id="Build_101"
    )

    output_file = "data/processed/Build_101_results.json"

    save_results_to_json(all_results, output_file)    

    duplicates = validate_test_results(all_results)

    print("\nData Validation Results")
    print("-----------------------")

    if duplicates:
        for duplicate in duplicates:
            print(
                f"Duplicate ID: {duplicate['test_case_id']} | "
                f"First Report: {duplicate['first_report']} | "
                f"Duplicate Report: {duplicate['duplicate_report']}"
            )
    else:
      print("No duplicate test case IDs found.")




    statistics = calculate_statistics(all_results)

    print("\nPCM Regression Campaign Summary")
    print("--------------------------------")

    print(f"Build ID         : Build_101")
    print(f"Total Test Cases : {statistics['total']}")
    print(f"Passed           : {statistics['passed']}")
    print(f"Failed           : {statistics['failed']}")
    print(f"Pass Percentage  : {statistics['pass_percentage']}%")
    print(f"Fail Percentage  : {statistics['fail_percentage']}%")

    print("\nTest Unit Details")
    print("-----------------")

    for test in all_results:
        print(
            test["test_unit"],
            "|",
            test["test_case_id"],
            "|",
            test["result"]
        )
