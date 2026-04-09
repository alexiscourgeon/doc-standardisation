from srci_docs.markdown_parser import (
    BulletListBlock,
    HeadingBlock,
    OrderedListBlock,
    ParagraphBlock,
    parse_markdown,
)


def test_parse_markdown_supports_ordered_lists() -> None:
    markdown = """# Titre

Paragraphe introductif.

1. Premier item
2) Deuxieme item

- Point libre
"""

    blocks = parse_markdown(markdown)

    assert isinstance(blocks[0], HeadingBlock)
    assert isinstance(blocks[1], ParagraphBlock)
    assert isinstance(blocks[2], OrderedListBlock)
    assert blocks[2].items == ["Premier item", "Deuxieme item"]
    assert isinstance(blocks[3], BulletListBlock)
