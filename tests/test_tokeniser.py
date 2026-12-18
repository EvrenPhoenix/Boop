from boop.tokeniser import CharTokeniser


def test_published_tokeniser_matches_the_default(boop1_dir):
    published = CharTokeniser.load(boop1_dir / "tokenizer.json")
    assert published.chars == CharTokeniser.default().chars
    assert published.vocab_size == 96


def test_vocabulary_is_newline_plus_printable_ascii():
    tok = CharTokeniser.default()
    assert tok.chars[0] == "\n"
    assert tok.chars[1:] == [chr(c) for c in range(32, 127)]


def test_round_trip():
    tok = CharTokeniser.default()
    text = "User: hi Boop! 1+1=2 ~ {ok}\nBoop: Boop! *wiggles* <3"
    assert tok.decode(tok.encode(text)) == text


def test_typographic_characters_are_normalised():
    tok = CharTokeniser.default()
    assert tok.decode(tok.encode("“hi” ‘there’ – yes — no")) == "\"hi\" 'there' - yes - no"


def test_unknown_characters_become_question_marks():
    tok = CharTokeniser.default()
    assert tok.decode(tok.encode("paw \U0001f43e é")) == "paw ? ?"
