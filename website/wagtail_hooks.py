from wagtail.admin.ui.tables import BooleanColumn
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import Enquiry


class EnquiryViewSet(SnippetViewSet):
    model = Enquiry
    icon = "mail"
    menu_label = "Enquiries"
    menu_order = 150
    add_to_admin_menu = True
    list_display = ["name", "email", "interest", "company", "status", BooleanColumn("emailed"), "created_at"]
    list_filter = ["status", "interest"]
    search_fields = ["name", "email", "company", "message"]
    list_export = ["created_at", "name", "email", "phone", "company", "country", "interest", "message", "status"]
    export_filename = "enquiries"
    copy_view_enabled = False
    inspect_view_enabled = True


register_snippet(EnquiryViewSet)

