import { registry } from "@web/core/registry";
import { KanbanController } from "@web/views/kanban/kanban_controller";
import { HrPresenceActionMenus } from "../search/hr_presence_action_menus/hr_presence_action_menus";

export class EmployeeKanbanController extends KanbanController {
    static components = {
        ...KanbanController.components,
        ActionMenus: HrPresenceActionMenus,
    };
}

const employee_kanban = registry.category("views").get("hr_employee_kanban");
registry.category("views").add("hr_presence_employee_kanban", {
    ...employee_kanban,
    Controller: EmployeeKanbanController,
});
