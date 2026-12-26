import json

import pytest

from web_lead_automation.demo import (
    DemoGenerationError,
    DemoGenerationRequest,
    DemoGenerator,
    ThemeKey,
    demo_slug,
)
from web_lead_automation.services.ai_content import DemoAIContent, GeneratedService


def _content(*, hero_title: str = "Gemlik'te bakım için kolay iletişim") -> DemoAIContent:
    return DemoAIContent(
        tone="Sade ve güven veren",
        hero_title=hero_title,
        hero_text="İşletmeyle hızlıca iletişim kurun ve doğrulanmış bilgileri tek yerde görün.",
        about_text="Bu demo yalnızca doğrulanmış işletme verileri ve kullanıcı tarafından incelenen içerikle hazırlanmıştır.",
        services=(
            GeneratedService(
                title="Hizmetleri Öğrenin",
                description="Sunulan hizmetler hakkında doğrudan işletmeden bilgi alın.",
            ),
            GeneratedService(
                title="Detaylı Bilgi Alın",
                description="İhtiyacınıza uygun seçenekleri işletmeyle görüşerek netleştirin.",
            ),
            GeneratedService(
                title="İletişim ve Konum",
                description="Telefon, WhatsApp ve konum bilgilerine kolayca ulaşın.",
            ),
        ),
        primary_cta_text="WhatsApp'tan Bilgi Al",
        secondary_cta_text="Telefonla Görüş",
        seo_title="Örnek Kuaför | Gemlik",
        seo_description="Örnek Kuaför için hazırlanmış demo web sitesi önizlemesi ve iletişim bilgileri.",
        content_notes=(),
    )


def _request(**overrides) -> DemoGenerationRequest:
    values = {
        "external_place_id": "ChIJ-example-place-id",
        "business_name": "Örnek Kuaför & Bakım",
        "sector": "kuaför berber",
        "content": _content(),
        "phone_number": "0224 123 45 67",
        "whatsapp_number": "0224 123 45 67",
        "address": "Gemlik, Bursa",
        "maps_url": "https://maps.google.com/example",
        "place_types": ("hair_salon",),
    }
    values.update(overrides)
    return DemoGenerationRequest(**values)


def test_demo_slug_is_safe_deterministic_and_does_not_expose_full_place_id() -> None:
    first = demo_slug("Şevval Güzellik & Bakım", "secret-place-id-123")
    second = demo_slug("Şevval Güzellik & Bakım", "secret-place-id-123")

    assert first == second
    assert first.startswith("sevval-guzellik-bakim-")
    assert "secret-place-id-123" not in first
    assert set(first) <= set("abcdefghijklmnopqrstuvwxyz0123456789-")


def test_generate_writes_html_and_manifest_with_reviewed_content(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)

    generated = generator.generate(_request())

    assert generated.regenerated is False
    assert generated.theme_key is ThemeKey.HAIR_BEAUTY
    assert generated.index_path.exists()
    assert generated.manifest_path.exists()

    html = generated.index_path.read_text(encoding="utf-8")
    assert "Gemlik&#x27;te bakım için kolay iletişim" in html
    assert "WhatsApp&#x27;tan Bilgi Al" in html
    assert "Telefonla Görüş" in html
    assert 'data-demo-theme="hair_beauty"' in html

    manifest = json.loads(generated.manifest_path.read_text(encoding="utf-8"))
    assert manifest["external_place_id"] == "ChIJ-example-place-id"
    assert manifest["theme"] == "hair_beauty"
    assert manifest["content"]["hero_title"] == "Gemlik'te bakım için kolay iletişim"


def test_find_index_path_returns_existing_demo(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)
    generated = generator.generate(_request())

    found = generator.find_index_path(
        external_place_id="ChIJ-example-place-id",
        business_name="Örnek Kuaför & Bakım",
    )

    assert found == generated.index_path


def test_remove_demo_deletes_only_target_lead_folder(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)
    target = generator.generate(_request())
    other = generator.generate(
        _request(
            external_place_id="place-other",
            business_name="Başka İşletme",
        )
    )

    removed = generator.remove_demo(
        external_place_id="ChIJ-example-place-id",
        business_name="Örnek Kuaför & Bakım",
    )

    assert removed is True
    assert not target.directory.exists()
    assert other.directory.exists()
    assert generator.remove_demo(
        external_place_id="ChIJ-example-place-id",
        business_name="Örnek Kuaför & Bakım",
    ) is False


def test_regenerate_reuses_same_folder_and_replaces_reviewed_content(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)
    first = generator.generate(_request())
    updated_content = _content(hero_title="Güncellenmiş hero başlığı")

    second = generator.generate(_request(content=updated_content))

    assert second.regenerated is True
    assert second.slug == first.slug
    assert second.directory == first.directory
    assert "Güncellenmiş hero başlığı" in second.index_path.read_text(encoding="utf-8")
    assert "Gemlik&#x27;te bakım için kolay iletişim" not in second.index_path.read_text(
        encoding="utf-8"
    )


def test_load_saved_draft_recovers_last_generated_editable_source(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)
    generator.generate(
        _request(
            theme=ThemeKey.GENERAL,
            brand_mark_text="ÖK",
            content=_content(hero_title="Kullanıcının düzenlediği başlık"),
        )
    )

    saved = generator.load_saved_draft(
        external_place_id="ChIJ-example-place-id",
        business_name="Örnek Kuaför & Bakım",
    )

    assert saved is not None
    assert saved.content.hero_title == "Kullanıcının düzenlediği başlık"
    assert saved.theme_key is ThemeKey.GENERAL
    assert saved.brand_mark_text == "ÖK"
    assert saved.sector == "kuaför berber"


def test_load_saved_draft_returns_none_when_lead_has_no_demo(tmp_path) -> None:
    saved = DemoGenerator(tmp_path).load_saved_draft(
        external_place_id="missing",
        business_name="Yeni İşletme",
    )
    assert saved is None


def test_load_saved_draft_rejects_tampered_manifest(tmp_path) -> None:
    generator = DemoGenerator(tmp_path)
    generated = generator.generate(_request())
    manifest = json.loads(generated.manifest_path.read_text(encoding="utf-8"))
    manifest["external_place_id"] = "another-place"
    generated.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(DemoGenerationError, match="another lead"):
        generator.load_saved_draft(
            external_place_id="ChIJ-example-place-id",
            business_name="Örnek Kuaför & Bakım",
        )


def test_different_place_ids_cannot_collide_on_same_business_name() -> None:
    first = demo_slug("Aynı İşletme", "place-1")
    second = demo_slug("Aynı İşletme", "place-2")
    assert first != second


def test_generate_rejects_blank_identity_fields(tmp_path) -> None:
    with pytest.raises(ValueError, match="external_place_id must not be empty"):
        DemoGenerator(tmp_path).generate(_request(external_place_id="   "))


@pytest.mark.parametrize("layout", ["hair_editorial", "hair_studio"])
def test_hair_v2_roundtrip_and_self_contained_media(tmp_path, layout):
    from base64 import b64decode
    import re

    generator = DemoGenerator(tmp_path)
    request = _request(layout=layout, whatsapp_number=None, brand_mark_text="OK")
    generated = generator.generate(request)
    html = generated.index_path.read_text(encoding="utf-8")
    assert f'<body data-layout="{layout}" data-visual-set="warm">' in html
    assert '<span class="brand-mark">OK</span>' in html
    assert 'name="robots" content="noindex, nofollow"' in html
    assert "işletmeye ait değildir" in html
    image = re.search(r'src="data:image/webp;base64,([^"]+)"', html)
    assert image and b64decode(image.group(1))[8:12] == b"WEBP"
    assert len(html.encode()) < 250_000
    assert 'href="tel:+902241234567"' in html
    assert 'href="https://maps.google.com/example"' in html
    assert "https://wa.me/" not in html
    assert 'class="service-index"' not in html
    for section in ("services", "about", "contact"):
        assert f'href="#{section}"' in html and f'id="{section}"' in html
    assert "data-demo-internal-navigation" in html
    draft = generator.load_saved_draft(external_place_id=request.external_place_id,
                                       business_name=request.business_name)
    assert draft.layout.value == layout
    assert draft.brand_mark_text == "OK"


def test_v1_manifest_without_layout_remains_classic(tmp_path):
    generator = DemoGenerator(tmp_path)
    request = _request()
    generated = generator.generate(request)
    old_manifest = json.loads(generated.manifest_path.read_text(encoding="utf-8"))
    old_manifest.pop("layout")
    generated.manifest_path.write_text(json.dumps(old_manifest), encoding="utf-8")
    draft = generator.load_saved_draft(external_place_id=request.external_place_id,
                                       business_name=request.business_name)
    assert draft.layout.value == "classic"
    assert 'data-demo-theme="hair_beauty"' in generated.index_path.read_text(encoding="utf-8")


def test_invalid_layout_does_not_replace_existing_demo(tmp_path):
    generator = DemoGenerator(tmp_path)
    generated = generator.generate(_request())
    before = generated.index_path.read_bytes()
    with pytest.raises(ValueError):
        generator.generate(_request(layout="untrusted"))
    with pytest.raises(ValueError):
        generator.generate(_request(layout="hair_editorial", theme=ThemeKey.AUTOMOTIVE))
    assert generated.index_path.read_bytes() == before


def test_v2_escapes_content_and_omits_unavailable_contact(tmp_path):
    generator = DemoGenerator(tmp_path)
    html = generator.generate(_request(layout="hair_studio", business_name="<script>Demo</script>",
                                       phone_number=None, whatsapp_number=None,
                                       address=None, maps_url="javascript:alert(1)")).index_path.read_text(encoding="utf-8")
    assert "&lt;script&gt;Demo&lt;/script&gt;" in html
    assert "<script>Demo</script>" not in html
    assert "javascript:alert" not in html
    assert 'href="tel:' not in html
    assert "Adres bilgisi eklenecek" not in html

@pytest.mark.parametrize("layout", ["hair_editorial", "hair_studio"])
def test_v24_only_confirmed_service_photos_and_manifest(tmp_path, layout):
    from base64 import b64decode
    import re
    content = _content().model_copy(update={"services": (
        GeneratedService(title="Saç kesimi", description="Saç kesimi hakkında bilgi alın."),
        GeneratedService(title="Sakal bakımı", description="Sakal bakımı hakkında bilgi alın."),
        GeneratedService(title="Fön", description="Fön hakkında bilgi alın."),
    )})
    req = _request(layout=layout, content=content, known_services=("ERKEK SAÇ KESİMİ","Sakal tıraşı", "Fön"))
    gen=DemoGenerator(tmp_path)
    rendered=gen.generate(req)
    html=rendered.index_path.read_text(encoding="utf-8")
    assert html.count('class="service-figure"')==3
    for category in ("cut","beard","style"):
        assert f"class=\"service-media service-media--{category}\"" in html
    assert html.count('AI üretimi temsili görsel · İşletmeye ait değildir.')==3
    assert html.count("data:image/webp;base64,")==2
    asset=re.search(r'background-image:url\("data:image/webp;base64,([^"]+)"\)',html)
    assert asset and b64decode(asset.group(1))[8:12]==b"WEBP"
    assert len(html.encode())<250_000
    saved=gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name)
    assert saved.known_services==req.known_services
    assert saved.layout.value==layout

def test_v24_no_photo_for_unconfirmed_generic_or_duplicate_cards(tmp_path):
    content=_content().model_copy(update={"services": (
        GeneratedService(title="Saç kesimi", description="Saç kesimi hakkında bilgi alın."),
        GeneratedService(title="Erkek saç kesimi", description="Kesim hakkında bilgi alın."),
        GeneratedService(title="Sakal bakımı", description="Sakal bakımı hakkında bilgi alın."),
        GeneratedService(title="Randevu", description="Fön veya saç kesimi için bilgi alın."),
    )})
    gen=DemoGenerator(tmp_path)
    req=_request(layout="hair_editorial",content=content,known_services=("Saç tıraşı",))
    result=gen.generate(req)
    html=result.index_path.read_text(encoding="utf-8")
    assert html.count('class="service-figure"')==1
    assert 'service-media service-media--cut' in html
    assert 'service-media service-media--beard' not in html
    assert 'service-media service-media--style' not in html
    result=gen.generate(_request(layout="hair_editorial",content=content,known_services=()))
    assert 'class="service-figure"' not in result.index_path.read_text(encoding="utf-8")
    result=gen.generate(_request(layout="classic",content=content,known_services=("Saç kesimi",)))
    assert 'class="service-figure"' not in result.index_path.read_text(encoding="utf-8")

def test_v24_old_manifest_missing_verified_services_and_invalid_values(tmp_path):
    gen=DemoGenerator(tmp_path)
    req=_request(layout="hair_studio")
    res=gen.generate(req)
    payload=json.loads(res.manifest_path.read_text(encoding="utf-8"))
    payload.pop("known_services")
    res.manifest_path.write_text(json.dumps(payload),encoding="utf-8")
    assert gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name).known_services==()
    payload["known_services"]="sac kesimi"
    res.manifest_path.write_text(json.dumps(payload),encoding="utf-8")
    with pytest.raises(DemoGenerationError):
        gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name)


@pytest.mark.parametrize("layout", ["hair_editorial", "hair_studio"])
@pytest.mark.parametrize("visual_set", ["warm", "atelier"])
@pytest.mark.parametrize("gallery_enabled", [False, True])
def test_v25_visual_set_gallery_roundtrip(tmp_path, layout, visual_set, gallery_enabled):
    gen=DemoGenerator(tmp_path)
    req=_request(layout=layout,visual_set=visual_set,gallery_enabled=gallery_enabled)
    result=gen.generate(req)
    html=result.index_path.read_text(encoding="utf-8")
    assert f'data-visual-set="{visual_set}"' in html
    assert ('class="atelier-tile atelier-hero"' in html)==(visual_set=="atelier")
    assert ('id="gallery"' in html)==gallery_enabled
    assert ('href="#gallery"' in html)==gallery_enabled
    if gallery_enabled:
        assert html.count('class="gallery-card"')==3
        assert "gerçek işletme portföyü, ürün veya hizmet örneği değildir" in html
    assert html.count('data:image/webp;base64,') == (1 + int(gallery_enabled and visual_set=="warm"))
    assert len(html.encode())<250_000
    restored=gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name)
    assert restored.visual_set.value==visual_set and restored.gallery_enabled is gallery_enabled


def test_v25_gallery_and_service_assets_once_and_size_bound(tmp_path):
    content=_content().model_copy(update={"services": (
        GeneratedService(title="Saç kesimi",description="Saç kesimi hakkında bilgi alın."),
        GeneratedService(title="Sakal bakımı",description="Sakal hakkında bilgi alın."),
        GeneratedService(title="Fön",description="Fön hakkında doğrudan bilgi alın."),
    )})
    req=_request(layout="hair_editorial",visual_set="warm",gallery_enabled=True,content=content,
                 known_services=("Saç kesimi","Sakal tıraşı","Fön"))
    result=DemoGenerator(tmp_path).generate(req)
    html=result.index_path.read_text(encoding="utf-8")
    assert html.count("data:image/webp;base64,")==3
    assert html.count('class="service-figure"')==3
    assert html.count('class="gallery-card"')==3
    assert len(html.encode())<325_000


def test_v25_old_manifest_defaults_and_invalid_preferences(tmp_path):
    gen=DemoGenerator(tmp_path)
    req=_request(layout="hair_studio")
    res=gen.generate(req)
    payload=json.loads(res.manifest_path.read_text(encoding="utf-8"))
    payload.pop("visual_set");payload.pop("gallery_enabled")
    res.manifest_path.write_text(json.dumps(payload),encoding="utf-8")
    restored=gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name)
    assert restored.visual_set.value=="warm" and restored.gallery_enabled is False
    old_html=res.index_path.read_bytes()
    for changes in ({"visual_set":"bad"},{"gallery_enabled":"false"},{"layout":"classic","gallery_enabled":True},
                    {"layout":"classic","visual_set":"atelier"}):
        with pytest.raises(ValueError):
            gen.generate(_request(**({"layout":"hair_studio"}|changes)))
        assert old_html==res.index_path.read_bytes()
    payload["gallery_enabled"]="false"
    res.manifest_path.write_text(json.dumps(payload),encoding="utf-8")
    with pytest.raises(DemoGenerationError):
        gen.load_saved_draft(external_place_id=req.external_place_id,business_name=req.business_name)
