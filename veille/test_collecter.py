"""Tests de veille/collecter.py, sans réseau. Lancement : python -m unittest veille/test_collecter.py"""

import io
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collecter  # noqa: E402

ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Nouveau</title><link rel="alternate" href="https://ex.org/nouveau"/><updated>2026-11-20T10:00:00Z</updated><summary>&lt;p&gt;Texte&lt;/p&gt;</summary></entry>
<entry><title>Ancien</title><link href="https://ex.org/ancien"/><updated>2026-10-01T10:00:00Z</updated></entry>
<entry><title>v1.0-alpha.1</title><link href="https://ex.org/alpha"/><updated>2026-11-21T10:00:00Z</updated></entry>
</feed>"""
RSS = b"""<rss><channel><item><title>Billet</title><link>https://ex.org/billet</link><pubDate>Mon, 23 Nov 2026 08:00:00 GMT</pubDate><description>Resume</description></item></channel></rss>"""
PAGE = b"""<html><body><a href="/blog/un-article/">Un article</a><a href="/a-propos">A propos</a><script>x()</script></body></html>"""
DEPUIS = datetime(2026, 11, 13, tzinfo=timezone.utc)


class Collecter(unittest.TestCase):
    def test_lire_sources(self):
        sources = collecter.lire_sources("# commentaire\n- id: a\n  url: https://ex.org\n  type: atom\n\n- id: b\n  type: page\n")
        self.assertEqual([s["id"] for s in sources], ["a", "b"])
        self.assertEqual(sources[0]["url"], "https://ex.org")

    def test_sources_du_depot(self):
        sources = collecter.lire_sources(collecter.SOURCES.read_text(encoding="utf-8"))
        self.assertLessEqual(len(sources), 25, "ADR-004 : 25 sources au plus")
        for s in sources:
            self.assertTrue({"id", "url", "type", "confiance", "justification"} <= s.keys(), s.get("id"))
            self.assertIn(s["confiance"], {"officiel", "pratique", "emergent"})

    def test_flux_fenetre_vus_et_exclusion(self):
        pages = {"https://f/atom": ATOM, "https://f/rss": RSS}
        sources = [
            {"id": "atom", "url": "https://f/atom", "type": "atom", "exclure": "alpha"},
            {"id": "rss", "url": "https://f/rss", "type": "rss"},
        ]
        etat = {"vus": {"https://ex.org/billet": "2026-11-23"}}
        resultat = collecter.collecter(sources, etat, DEPUIS, telecharger=pages.__getitem__)
        self.assertEqual([c["url"] for c in resultat["candidats"]], ["https://ex.org/nouveau"])
        self.assertEqual(resultat["candidats"][0]["extrait"], "Texte")
        self.assertEqual(resultat["requetes"], 2)

    def test_page_liens_et_empreinte(self):
        source = {"id": "blog", "url": "https://ex.org/blog", "type": "page", "liens": "/blog/[a-z0-9-]+/?$"}
        resultat = collecter.collecter([source], {}, DEPUIS, telecharger=lambda url: PAGE)
        self.assertEqual([c["url"] for c in resultat["candidats"]], ["https://ex.org/blog/un-article/"])
        sans_liens = {"id": "chg", "url": "https://ex.org/chg", "type": "page"}
        resultat = collecter.collecter([sans_liens], {}, DEPUIS, telecharger=lambda url: PAGE)
        self.assertEqual(len(resultat["pages_modifiees"]), 1)
        etat = collecter.marquer({}, resultat, DEPUIS)
        resultat = collecter.collecter([sans_liens], etat, DEPUIS, telecharger=lambda url: PAGE)
        self.assertEqual(resultat["pages_modifiees"], [])

    def test_page_liens_dates_par_url(self):
        page = b'<a href="/changelog/2026-11-20-copilot-neuf/">Neuf</a><a href="/changelog/2026-11-01-copilot-vieux/">Vieux</a>'
        source = {"id": "chg", "url": "https://ex.org/changelog/", "type": "page", "liens": "/changelog/.*copilot"}
        resultat = collecter.collecter([source], {}, DEPUIS, telecharger=lambda url: page)
        self.assertEqual([(c["url"], c["date"]) for c in resultat["candidats"]], [("https://ex.org/changelog/2026-11-20-copilot-neuf/", "2026-11-20")])

    def test_reponse_trop_volumineuse(self):
        with mock.patch.object(collecter, "TAILLE_MAX", 3), mock.patch("urllib.request.urlopen", return_value=io.BytesIO(b"1234")):
            with self.assertRaisesRegex(ValueError, "plus de"):
                collecter.telecharger("https://ex.org")

    def test_domaines_dans_la_liste_blanche(self):
        """Un domaine absent de la liste blanche documentée serait refusé dans l'environnement cloud."""
        doc = (collecter.RACINE / "scheduled-task.md").read_text(encoding="utf-8")
        autorises = set(re.search(r"```text\n(\s+agents\.md\n.*?)```", doc, re.DOTALL)[1].split())
        sources = collecter.lire_sources(collecter.SOURCES.read_text(encoding="utf-8"))
        self.assertEqual({urlsplit(s["url"]).hostname for s in sources}, autorises)

    def test_erreur_isolee(self):
        def panne(url):
            raise OSError("hors ligne")
        resultat = collecter.collecter([{"id": "x", "url": "https://x", "type": "rss"}], {}, DEPUIS, telecharger=panne)
        self.assertEqual(resultat["erreurs"][0]["source"], "x")

    def test_marquer_purge(self):
        etat = {"vus": {"https://vieux": "2026-01-01"}}
        collecte = {"candidats": [{"url": "https://neuf", "date": "2026-11-26"}, {"url": "https://lien-de-page", "date": None}], "pages_modifiees": []}
        nouvel_etat = collecter.marquer(etat, collecte, datetime(2026, 11, 27, tzinfo=timezone.utc))
        self.assertEqual(nouvel_etat["vus"], {"https://lien-de-page": "permanent", "https://neuf": "2026-11-27"})
        plus_tard = collecter.marquer(nouvel_etat, {"candidats": [], "pages_modifiees": []}, datetime(2027, 6, 1, tzinfo=timezone.utc))
        self.assertEqual(plus_tard["vus"], {"https://lien-de-page": "permanent"})
        self.assertEqual(nouvel_etat["derniere_execution"], "2026-11-27")


if __name__ == "__main__":
    unittest.main()
