from pipeline.normalize import normalize, normalize_ar, normalize_latin


def test_ar_hapus_harakat_dan_tatwil():
    assert normalize_ar("الْعِلْمُ") == "العلم"
    assert normalize_ar("العـــلم") == "العلم"


def test_ar_samakan_huruf():
    assert normalize_ar("أحمد إسلام آمن") == "احمد اسلام امن"
    assert normalize_ar("مدرسة") == "مدرسه"
    assert normalize_ar("مصطفى") == "مصطفي"


def test_latin_kecil_tanpa_diakritik():
    assert normalize_latin("Pendidikan ISLAM café") == "pendidikan islam cafe"


def test_gabungan_tidak_merusak_arab():
    assert normalize("  Kitab   الفِقْهُ  ") == "kitab الفقه"
    assert normalize(None) == ""
