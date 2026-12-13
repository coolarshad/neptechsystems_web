from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock

ICON_CHOICES = [
    ("layers", "Layers"),
    ("drop", "Drop / oil"),
    ("car", "Vehicle"),
    ("leaf", "Leaf"),
    ("code", "Code"),
    ("chart", "Chart"),
    ("shield", "Shield"),
    ("file", "Document"),
    ("truck", "Truck"),
    ("users", "People"),
    ("flask", "Lab flask"),
    ("globe", "Globe"),
    ("clock", "Clock"),
    ("lock", "Lock"),
    ("bolt", "Bolt"),
    ("wallet", "Wallet"),
    ("box", "Box"),
    ("wrench", "Wrench"),
    ("check", "Check"),
    ("cloud", "Cloud"),
    ("phone", "Phone"),
    ("sparkle", "Sparkle"),
]


class FeatureBlock(blocks.StructBlock):
    icon = blocks.ChoiceBlock(choices=ICON_CHOICES, default="check")
    title = blocks.CharBlock(max_length=80)
    text = blocks.TextBlock()

    class Meta:
        icon = "pick"
        template = "website/blocks/feature.html"


class StepBlock(blocks.StructBlock):
    title = blocks.CharBlock(max_length=80)
    text = blocks.TextBlock()

    class Meta:
        icon = "list-ol"


class FAQBlock(blocks.StructBlock):
    question = blocks.CharBlock(max_length=200)
    answer = blocks.RichTextBlock(features=["bold", "italic", "link", "ul", "ol"])

    class Meta:
        icon = "help"


class StatBlock(blocks.StructBlock):
    value = blocks.CharBlock(max_length=20)
    label = blocks.CharBlock(max_length=60)

    class Meta:
        icon = "order"


class CTABlock(blocks.StructBlock):
    title = blocks.CharBlock(max_length=120)
    text = blocks.TextBlock(required=False)
    button_text = blocks.CharBlock(max_length=40, default="Talk to us")
    button_link = blocks.CharBlock(max_length=200, default="/contact/", help_text="A path like /contact/ or a full URL")

    class Meta:
        icon = "pick"
        template = "website/blocks/cta.html"


class ImageBlock(blocks.StructBlock):
    image = ImageChooserBlock()
    alt = blocks.CharBlock(max_length=200, help_text="Describe the image for search engines and screen readers")
    caption = blocks.CharBlock(max_length=200, required=False)

    class Meta:
        icon = "image"
        template = "website/blocks/image.html"


class QuoteBlock(blocks.StructBlock):
    quote = blocks.TextBlock()
    attribution = blocks.CharBlock(max_length=120, required=False)

    class Meta:
        icon = "openquote"
        template = "website/blocks/quote.html"


RICH_FEATURES = ["h2", "h3", "bold", "italic", "link", "ul", "ol", "hr", "blockquote", "code"]


class BodyBlock(blocks.StreamBlock):
    heading = blocks.CharBlock(form_classname="title", icon="title", template="website/blocks/heading.html")
    paragraph = blocks.RichTextBlock(features=RICH_FEATURES, template="website/blocks/paragraph.html")
    image = ImageBlock()
    quote = QuoteBlock()
    features = blocks.ListBlock(FeatureBlock(), template="website/blocks/feature_grid.html", icon="grip")
    cta = CTABlock()
    embed = blocks.RawHTMLBlock(
        icon="code",
        help_text="Only paste code you trust (e.g. a YouTube embed).",
    )
