import { registry } from "@web/core/registry";
import { SignatureInputPlugin } from "@html_editor/main/media/signature_input_plugin";

registry.category("mass_mailing-plugins").add(SignatureInputPlugin.id, SignatureInputPlugin);
