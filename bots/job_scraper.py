import logging
from helpers.browser import BrowserHelper

logger = logging.getLogger(__name__)


class SinResultadosError(Exception):
    pass


def scrapear_ofertas(keyword: str = "python") -> list:
    browser = BrowserHelper(headless=False)
    try:
        url = f"https://www.bumeran.com.ar/empleos-busqueda-{keyword.replace(' ', '-')}.html"
        browser.abrir(url)
        page = browser.page

        # esperar que cargue algo — resultados o mensaje de sin resultados
        page.wait_for_load_state("networkidle", timeout=15000)

        # verificar si hay resultados
        sin_resultados = page.query_selector("text=No encontramos lo que estás buscando")
        if sin_resultados:
            raise SinResultadosError(f"Sin resultados para: {keyword}")

        page.wait_for_selector("[id^='header-col-job-posting-']", timeout=10000)
        headers = page.query_selector_all("[id^='header-col-job-posting-']")
        ofertas = []

        for header in headers:
            card_id  = header.get_attribute("id").replace("header-col-job-posting-", "")
            data_col = page.query_selector(f"#data-col-job-posting-{card_id}")
            titulo   = header.query_selector("h2")
            empresa  = header.query_selector("div.sc-jtEaiv h3")
            ubicacion = data_col.query_selector("h3") if data_col else None

            ofertas.append({
                "titulo":    titulo.inner_text()     if titulo     else "",
                "empresa":   empresa.inner_text()    if empresa    else "",
                "ubicacion": ubicacion.inner_text()  if ubicacion  else "",
            })

        logger.info(f"Encontradas {len(ofertas)} ofertas")
        return ofertas

    finally:
        browser.cerrar()