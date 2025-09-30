import { test, expect } from "@odoo/hoot";
import { getState } from "@hr/views/hr_employee_action_helper/hr_employee_action_helper";

test("HrEmployeeNoContentHelper hideHelper", () => {
    const expected = "hide";
    let isOnboarding = true;
    let hasEmployeeRights = true;
    const employees = 2;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, expected);

    // Whatever the changed value, as there are employees in the view, it should still hide the helper
    isOnboarding = false;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, expected);

    hasEmployeeRights = true;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, expected);
});

test("HrEmployeeNoContentHelper onboarding", () => {
    const isOnboarding = true;
    let hasEmployeeRights = true;
    const employees = 0;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, "showOnboardingLoadSample");

    hasEmployeeRights = false;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, "showOnboardingMessage");
});

test("HrEmployeeNoContentHelper regular helper test", () => {
    const isOnboarding = false;
    let hasEmployeeRights = true;
    const employees = 0;
    let isSearching = false;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, isSearching, "showEmptyCreate");

    hasEmployeeRights = false;
    _testHelperState(isOnboarding, hasEmployeeRights, employees, isSearching, "showEmpty");

    isSearching = true;
    _testHelperState(
        isOnboarding,
        hasEmployeeRights,
        employees,
        isSearching,
        "showSearchNoResults"
    );
});

function _testHelperState(isOnboarding, hasEmployeeRights, employeesCount, expected) {
    const helperType = isOnboarding ? "onboarding" : "regular";
    const helperState = getState(employeesCount, helperType, hasEmployeeRights);
    expect(helperState._state).toBe(expected, {
        message:
            `For isOnboarding: ${isOnboarding} - hasEmployeeRights: ${hasEmployeeRights} - employeesNbr: ${employeesCount} ` +
            `=====  Expected '${expected}', got '${helperState._state}'.`,
    });
}
