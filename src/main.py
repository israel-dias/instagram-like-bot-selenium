import os
from time import sleep

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    NoSuchElementException,
    ElementNotVisibleException,
    ElementNotSelectableException,
)
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def iniciar_driver(download_dir: str):
    chrome_options = Options()

    arguments = [
        "--lang=pt-BR",
        "--window-size=800,600",
        "--incognito",
        "--disable-notifications",
    ]
    for arg in arguments:
        chrome_options.add_argument(arg)

    chrome_options.add_experimental_option(
        "prefs",
        {
            "download.default_directory": download_dir,
            "download.directory_upgrade": True,
            "download.prompt_for_download": False,
            "profile.default_content_setting_values.automatic_downloads": 1,
        },
    )

    driver = webdriver.Chrome(options=chrome_options)

    wait = WebDriverWait(
        driver,
        10,
        poll_frequency=1,
        ignored_exceptions=[
            NoSuchElementException,
            ElementNotVisibleException,
            ElementNotSelectableException,
        ],
    )
    return driver, wait


def main():
    load_dotenv()

    ig_user = os.getenv("IG_USER")
    ig_pass = os.getenv("IG_PASS")
    target_profile = os.getenv("TARGET_PROFILE", "devaprender")

    if not ig_user or not ig_pass:
        raise SystemExit("Defina IG_USER e IG_PASS no arquivo .env (não suba isso pro GitHub).")

    download_dir = os.path.join(os.getcwd(), "downloads")
    os.makedirs(download_dir, exist_ok=True)

    driver, wait = iniciar_driver(download_dir)

    try:
        driver.get("https://www.instagram.com/")

        campo_usuario = wait.until(EC.element_to_be_clickable((By.NAME, "username")))
        campo_usuario.send_keys(ig_user)
        sleep(1)

        campo_senha = wait.until(EC.element_to_be_clickable((By.NAME, "password")))
        campo_senha.send_keys(ig_pass)
        sleep(1)

        botao_entrar = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[text()='Entrar']")))
        botao_entrar.click()

        sleep(10)

        while True:
            driver.get(f"https://www.instagram.com/{target_profile}/")
            sleep(5)

            postagens = wait.until(EC.visibility_of_any_elements_located((By.XPATH, "//div[@class='_aagu']")))
            postagens[0].click()
            sleep(3)

            elementos_postagem = wait.until(
                EC.visibility_of_any_elements_located((By.XPATH, "//div[@class='_abm0 _abl_']"))
            )

            if len(elementos_postagem) == 6:
                elementos_postagem[0].click()
                print("Curtiu a postagem. Dormindo 24h...")
            else:
                print("Postagem já foi curtida. Dormindo 24h...")

            sleep(86400)

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
