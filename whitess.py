import os
import sqlite3
import random
import asyncio
import time
from aiogram import Bot, Dispatcher, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message
from aiogram.filters import Command

API_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '8561524724:AAFBipfgfeUzsf507ZuIc2nmVv6g_JRylOI')

db_dir = 'db'
if not os.path.exists(db_dir):
    os.makedirs(db_dir)

db_path = os.path.join(db_dir, 'scores.db')

# Словарь для отслеживания времени последнего использования команды /whites
user_cooldowns = {}


def get_connection():
    return sqlite3.connect(db_path)


# Убедимся, что таблица создана правильно
with get_connection() as conn:
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS scores (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        points INTEGER DEFAULT 0
    )
    ''')
    conn.commit()

bot = Bot(token=API_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
router = Router()
dp.include_router(router)

# Каждое событие теперь имеет свой уникальный текст, изображение и количество очков
events = [
    {
        'text': "🎉 Вы успешно попали в событие 'Шашлык на буньке'!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczManY7u5Pcl9u5K2NKCjwIZNBe2xHF5ChT1bCX5MtbVQl-e9l0fvy89E3xcJCK-4vO5bgt6Mj9cRNyVkWQOqCl6uY03Sz6t3BcCgM3ZyKVfpsSYuGX0Rfk5MPguiISU55eSE5V-i6T2ThtMlb5dBcQe=w828-h468-s-no-gm?authuser=0',
        'points': 16  # Положительные очки
    },
    {
        'text': "😞 К сожалению, вы попали в событие Прима на велтоне.",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOHScvuOqcTR8zO9fiXiFfY5mMQmthVu99QFbwUq59OAIUPC4wR7fgMb8Nqxmp8xBgrQWhZHO-_dPk2cCgwF7h2hM1Qcam9Wzo5zunBaDccCm1FkO9Hg79CgdZ2aTjP5Dd_xs1sC69PBZLgk1ULvtL6=w700-h934-s-no-gm?authuser=0',
        'points': -17  # Отрицательные очки
    },
    {
        'text': "😞 К сожалению, вы попали в событие Санько сломал спину.",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPI60eoSWIACJVVUhWgCPZaEYrWgiGte9gItxob97Jv7NhxrgpZlFEQJ2rFjzjDqt7Ae6prv1OEpROZ5bfwQwrMhXQOPGqJ61CgLnOdQOITmXubtth7I6meUZ6PNjJk0PIUEoti0H6DI4RyvCyXz7Ma=w828-h831-s-no-gm?authuser=0',
        'points': -19  # Отрицательные очки
    },
    {
        'text': "😞 К сожалению, вы попали в событие Иван упал от тяги 80 мг.",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPnd3zDdeVq07GVXRfTvm94aNvLx_omgGw11-MJh6r6WvVgQ4bLKmQGwGEpMfAwbEcIWV_eQK09xuq8ycr3f8vv2xQBe_hAvSXcYM2TEJNn98G49xhED-CyHcGFUjpmSe2MbNCc9z8J7165w7Yt5aVv=w525-h934-s-no-gm?authuser=0',
        'points': -6  # Отрицательные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие С Макара сняли ТШ!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOfb1gyZJJZnEiSFhuojnmLknBrbA5a_VABAGZG3SoC5WMdtsMLSZ7cQSug1eTg-O-a7xn-xse0NZNkFjpR8oJUHioM_hPUCg-b0Fmo_HbFjnEkTenbpKEPPE6wj06Ucc_dJUgwcDSPJbP-9f_7cVGX=w504-h934-s-no-gm?authuser=0',
        'points': 7  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Объединение Южки и Вайтес!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPgzLsdjAanyLB8QRRyhCaSVUDkfEZUoiv2ylc4qtERjjjepbDE0oUm1uoABPCMBtBPXzYiCUkL-NbIz-fh4negx-H3VlbduYdAAxkeT4_GzvPP8R3tx0Hkv5S_9eLSSTC5hahCrkpQRotHpzKGgsO0=w1245-h934-s-no-gm?authuser=0',
        'points': 27  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Парад на Жк Режиссер!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPfTkCDySj7RFNskJsHoY7IKVluvy7rVVVS8CuLgdi8vNCqJBT4LOgfOf4IyDPq12ihKaFBcVCBcM-lKwc6XbdFcaIRgmSCv2NJxzLq9KG92so6-Mo4XJYx-TFXs1R-PegdguK91nt7qvhK_EO21X4V=w1245-h934-s-no-gm?authuser=0',
        'points': 19  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Треп хата у Макара!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczNoaaFzzSXivdoj3WVCrd0iqic369wm8gqIyd9X6onkhptEWL6UDZoFw4D6TOPhR2rSsxX8vk3dtjS-L3wBnalBQdkDPv-QeA0258xtmj4eTALcQ0WXNbGoPc1J-K6KPOhnco23RlOxK4HaNBKG-6CI=w700-h934-s-no-gm?authuser=0',
        'points': 22  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Колба с Родионом на Симфонии 34!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOtYxel5rvAKvDYk4rtszyjqyT7O8m1Ff-NepsRnfpmKkae2Ogr0wPq8tYP7Vu8INRmnn5y1TyJr8E7XlI3uuRuOb-DbLhWSoDDgvo1kaHE5y7yZEhI4ru_iUyr8yKJFVObbcEm4g1Is5Y---Hwdk8e=w1245-h934-s-no-gm?authuser=0',
        'points': 27  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Дисс про Макара на крыше!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczO2rXaxygKFtyqKv3a1t_Gexx5zwK11W52Mdc170BWe87hfvyq7BRQ4NKI33RU0Lm6yZ1bnvhA6Pgl5MtcrPA5Mk08eP7Ua5naCmZRCzRa_-2zKYnozBIRkHvHTPHztk427llHbt9mlIMehriDzcKqN=w700-h934-s-no-gm?authuser=0',
        'points': 14  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Закуп на Савеловском!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczM11py5B-eD6Wp96ziF8Abrobw_EdzvvzS6ORHdJJuu5U6DxCppjuE_5kftVIp2yQWL7h8t6i466rG6t56gOT0IaPXy8K2aNNjEjl7A9V2RkI8bStplSHM9J1iq9TKHORI66KPaUjYeJh7mWbU8Yq14=w700-h934-s-no-gm?authuser=0',
        'points': 5  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Прятки по школе!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOGNfE78L-a7WRUG9mvcG4wBxrqZO6_1jhtsCxRtL5I06sGlzcI-cTVNWn2HqBsbDFaGde4AYoQCgNRRVMWmIMBpOUzeVzA7ILeTEB-H0ei_2cxjdy12XdW4aHwJv_2eAZSWiEPW8dSG_q8jgk_SWDo=w700-h934-s-no-gm?authuser=0',
        'points': 9  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Катка в гартике!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMDj7Y-K8YG1PhdrLAOP7i4kTpLjdJN_rn4scmfb7YfvNvYen78DmGV7EwfaUI91vr8Eu7b41cNu6TFvJFkZsOg9kdzsgWTpIaR4eElJFkJcJ_1DjYU-ndq-pClSAG-Wm4OmcTMK3Zbqe2YhYrRlnfu=w1245-h934-s-no-gm?authuser=0',
        'points': 3  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Вышка РЦ-1!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczP-TbjXFKxg4di4pJjkF_o42ggKBsn7KTbnpyUIytXmyp3IwVRWS1EIxudmDXG2cTIRszPmWBMF_1SOuds653fNOtS7HDdRdg66X21KZHD_m0fFeBMC0aiNYjm86Yfo9Ciflvwm54rbsAlW8qmTIeuJ=w700-h934-s-no-gm?authuser=0',
        'points': 14  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Каменоломни!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMU3eC4YHFrp430XX8rHubRMspB9LWnm2oe6mw1NPkePQUjA0jnV52LzR4ClDVJtcfjjLCr7Zhl3gSRv0YeZO7TgFO2oZSwK5hDwddAH__RsINNvQgb77YW_1Tvo2fyNYRlobi65aj7s79y0Pet8oi9=w1245-h934-s-no-gm?authuser=0',
        'points': 6  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Запал на заводе!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPEZy7uqVxanuV-oKHVbim9I71NJYjkztrd2ETaLSPvY67DUB4Xz07Ioa2IPd-jaZOVrcLk2sf7YUu_vUoUhlOrPlfTJAY3cYsVd86xr7Y_b6J8N2WAKyeJYXII6nOC1uxBxBtUo8ulKlz__NrDDEkj=w525-h933-s-no-gm?authuser=0',
        'points': -10  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Каток с компанией!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMSeEqtYyksby2dzYGpemTGNesRWqxwoSuRabmOn2Aegx0GYQPYmOBtXIshi7y96VCQ47sNDs9i46mlENaqQmfjdmDLxFc7zpBEQgv-7uf2_pSdBdTdYSy8X0hR3lNIxuVkEO33mxUNlIa0SzguJ0jj=w1245-h934-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Незабываемый руф Копыто ишака!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOenp3frccG5Z8IC7VKHYXwaZs-ueXlfKoO3-HMaclR-OREFlM-vUKGD314G_RbCQrCq3p1ZubrOXHeuuGNyjkl6lvyBIQIznxgQ4vZzTEXPqjWJmf--RSvcfiXzzhTR-2ctmqg6HY4XXejVQCAqTyM=w700-h933-s-no-gm?authuser=0',
        'points': 19  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Основание Whites в руфинге!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOOml-EfX7AKct0TH1AIn-KgpqxZgDh7zVpMkQlk7RbQQZQVv8JOztlyukPyFpYIRLNjJjEUDhZDuXeTkzMkr-XI-uFXyUnVLQJ2WsNxQ6rXTDk-MtXrllrPFnSnWgtI5t3J7OUtUjNwERR1oBInwFF=w858-h643-s-no-gm?authuser=0',
        'points': 20  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Первая база Whites!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPh5tqe3wS_SMNjzLVAKP8304v35duHG3ZSZ8HUtHGVp-N4y3AsWmNNUgxgy5KPXmepqPV17gUne9I8LBqqdvJo4yZcduXsIYDRz6SFVUzH7ZXWJv-3otcqISWoXA32UyjX21rGiMtnp2jAVSct-XHH=w858-h644-s-no-gm?authuser=0',
        'points': 14  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Бутерброды!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMMDdNkN7da8eSPn-lPotGeC84BKiOo5jO1FG2XThfWp_rd7emGdk88vg8Y8dG8yHgP-mV9sLHFTSOZaf9y3oJpAxhXy2Awn3R5UpkYEKw_vSKJgBayDujW7UIFrx4mdYV5BRy234kPLg7Yy6av9STE=w700-h933-s-no-gm?authuser=0',
        'points': 5  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Бухич на хате Витали!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczM-2dq9I_0M0-IuB8hQUEO76QIVlD8UqoXaQsRgKMzajUkbL_krerLZV-KdUmsw5rTuBZDoCOk7SRjQKFZYel3IVaeLd-qCzl8n0_S_eyfIv2zkQEUgk4lw_V4gJbj8uox4ncYkoXHX_-Zj9GCnxts_=w858-h644-s-no-gm?authuser=0',
        'points': 8  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Др Тимохи в Острове мечты!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczN8ulTWMrx1Y2D2c8Re2OqTQa747VBM0BBgpmiZqwwne1DWr8Ks_thiMy_t9vxXCBFmzUGh_9uMBapVqcatzJUcEHhOLZo_e8T70U8gqfU8hmnnfe7cF65hokZJRmFLerwRkoJ1nVBlxg8Wa90nfaLy=w700-h933-s-no-gm?authuser=0',
        'points': 20  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Сходка Щербинки!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMt-KE0B9MUcJu0UXwKBK6gUDM__OZsHlmYrQjv_eqq_DKsiEdFoVjNsqquCVGijF8sYgjZXGENA6mlxx02jAWgUVAOhgi2HfNaiFo05fDRm65r-AsZTBEZ1wcs2m4s9VbnvjZ91XUJHXfnkGxTAZGC=w858-h644-s-no-gm?authuser=0',
        'points': 6  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Тимоха минус палец!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMxEjp1uvsQFCyUci-kKhxVRzm4FAD8TS9ZXSxQA-S3iWaL7prLRfEqEnPQ52e3_YO0_IbdUl0U0-zmf0VeAJdhhT3P9hy56bHdxrrn0JC7zkk-mTOG402Et4C4wslACyzYdg1nWjLlR2aSMr3DY3Nj=w700-h933-s-no-gm?authuser=0',
        'points': -7  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Макар спиздил рыбу!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMup_vHlfex393zr__wjIKTQ76KHJfjpXvoK079NnAGiyvfU8bl947eC4n1kfQnFETxsY7PI56EIw76S2Pr-kma5U9aU5K06LY2ZFLIqCmPrlxtIEOJU7bO2bV8htU08xcceLTe8CvniaANITbzKamq=w700-h933-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Чекиста принял Юсуф с зацепчика!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczNAl81Jze1EglhEIX5ScgMVP-bgoq-X-vqHZ0vJe9zwjk4gAiRiWwq-8yNC1O2NiKg5ej-oOa-m0hi06Af7WRwpbFvbOLofcuRb854Vg7mu8JWlDoIp80ckGA-h4Bh6uJZMAnR5LMwQtmbZuTJRGd3K=w828-h477-s-no-gm?authuser=0',
        'points': -8  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Поход в кино!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczM8GUF37T2X9p-2l4ICO-7a6d4PvER7wl6CuVwJGQZQ7oberS5D8d3pGhafI1hiHIv6VUP0yZ2Ra8uK7B1YpAsG86xMrbRgMj3kHtGDXjwF0m2mhDiKKHx64s40SJT9I2NrdviU6D17YQMGwRuSSnSJ=w1245-h934-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Новый Год у Whites!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMXAinUATjFt6mN7nAtO4E-NrOVsIHYF8hyvabk7dyz8sbV_E_o7BvcZEn9nrpSPWVda-v2Th0rlSn9ii2Ctu_3ZF2E85QUAmTYxBXPSR1sCVmyvoRszXeSbhOPfIw2AXWx4RKwfcEYDwnPUulHIuos=w700-h934-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Спячка после нг!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczNFNkkyVNGqN7rPQ1lKmqfe-YTb3qIwmhaaraulCflZwgKBTkcMZalRpRwJJfDKMLnZTnhMIAi7QXXkAKKk-jIW4XHk2f7aYLzY4LKpIbB_fHbWjh9xP94uNt9x4JXOuDohbGquu1nyzHS3qf8bo404=w627-h836-s-no-gm?authuser=0',
        'points': 5  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Суперкласс Гошана по приготовлению мясца!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczM1OZ07R_goMcVoUYJNThp3i2AqvtEcfXdLzRxnqscZ3mUly9MYFD_7ue3yHW8-PEE8TBRlJyqdSD1WBcqtsm1vJhCCiug15m7xoJgbg28p0F5lwvvW9MqM8mTQELiJEn3M6aJEL_kXCapTHchhIvZ6=w627-h836-s-no-gm?authuser=0',
        'points': 7  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Кристина не делится алкашкой!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPLoQanvnp4QNjwuV4E9ublgwBPEC1iuXoFotcYZlobOoEyMeeiHy1bDvITk45PHBViCuRL8B1l7Or-f2WDpeDi8c5L92tE30t5ruu3ugVFe0g9Amm-DHu24Io8nfQjxV16mxNk1k9iODkRQVFKy07m=w650-h805-s-no-gm?authuser=0',
        'points': -2  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Пирогова разъебала подик своего парня!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczN1ZKfEqNJTOr2kYXGKa_W1AAzyPWdRmcwNQuS6-rK6RNo5jL8VLqztD-RE4cOLI3qsRSw4fjwJ9yPOQ7hjrFvc0_0_bTqX21ZY5nK1o-plkuU-zw5W7vOV9ijfUS1CIhyaijI-LgJ_ZK1pDVvw1kja=w627-h836-s-no-gm?authuser=0',
        'points': -4  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Ебанутая бомба Whites!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczPjZONoe4_1y5ne6FcXzEF_sAZix5iMxZGxFM5W8EFs3cEndyPNrfgwSBY-KQycFwqaIf0iigvhSqkmEqwfPZBLG9mh1EJxyo2CQvhY_Nl-l_dYkTjiMEeEeGB5obcHFbMxim5DNKdGCmNSVzHzULgI=w525-h934-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Ограбление магазина Лента!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczO3WbEY6fJ0dKwI0pPH4QSE2TEFr84Y5i7_fzAbaZu2dOuxsXyXi1tn8vAmBGH9Zfr-S02U6SzIq4vc5SKPt3FcRygHNG48SmZD1cozyPeCCjl-ne6hQH6lNUKLV7YAPOZSrOd7eIhQbpOyH0zEUJMV=w627-h836-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "🎉 Вы успешно попали в событие Парад на руф Бутово Молла!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczOd0LBPbV0sfQlHx0Ick8G4lL_tTl1LNSpLhzBS5bEfLLXCMSpRprfyaa8nTAsZ8OhCFe0RKfPv_zj7zNydY0AuFFkaJhcbvej5aLLF43DdfHtwmzgeXvgQ-4sgJxnzL8jGtfjn4andKhsX7PXfuxvf=w627-h836-s-no-gm?authuser=0',
        'points': 12  # Положительные очки
    },
    {
        'text': "😥 К сожалению вы попали в событие Прим в Акварели!",
        'image_url': 'https://lh3.googleusercontent.com/pw/AP1GczMqE5cO17MxrfU90lbKBxK6b9Ihj1dObMVH-W6NouQQMXzL-ewttsJkxsuY4rhGUdn98S2C695COqh_p1ky-xtNAQwUZkc4jKMW0Nc8RzBTlgbxyTmsRR-rJ4u3J-eF1JZ7ln9HtpJJp1dBQGNxUcVn=w627-h836-s-no-gm?authuser=0',
        'points': -5  # Положительные очки
    },
]


def update_score(user_id: int, username: str, delta: int) -> tuple:
    """Обновляет счет пользователя, не позволяя ему уйти ниже 0"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT points FROM scores WHERE user_id=?', (user_id,))
        result = cursor.fetchone()

        if result:
            current_points = result[0]
            new_points = max(0, current_points + delta)  # Не позволяем уйти ниже 0
            actual_delta = new_points - current_points  # Реальное изменение

            # Обновляем username при необходимости
            cursor.execute('UPDATE scores SET points=?, username=? WHERE user_id=?',
                           (new_points, username, user_id))
        else:
            # Для нового пользователя
            new_points = max(0, delta)
            actual_delta = delta
            cursor.execute('INSERT INTO scores (user_id, username, points) VALUES (?, ?, ?)',
                           (user_id, username, new_points))

        conn.commit()

    return new_points, actual_delta


# ... (предыдущий код остается без изменений до обработчиков команд)

@router.message(Command('start'))
async def start_handler(message: Message):
    await message.answer(
        "🎰 Добро пожаловать в игру Случайные События! 🎰\n\n"
        "📋 Доступные команды:\n"
        "/my_score - ваш текущий счет\n"
        "/top - топ 10 игроков\n"
        "/whites - попасть в случайное событие Whites\n"
        "/about - информация о боте\n\n"
        "⚠️ Команду /whites можно использовать раз в 30 минут"
    )


@router.message(Command('my_score'))
async def my_score_handler(message: Message):
    user_id = message.from_user.id
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT points FROM scores WHERE user_id=?', (user_id,))
        result = cursor.fetchone()
    points = result[0] if result else 0
    await message.answer(f"Ваши очки: {points}")


@router.message(Command('top'))
async def top_users_handler(message: Message):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(scores)")
        columns = [column[1] for column in cursor.fetchall()]

        if 'username' in columns:
            cursor.execute('SELECT username, points FROM scores ORDER BY points DESC LIMIT 10')
            top_users = cursor.fetchall()
        else:
            cursor.execute('SELECT user_id, points FROM scores ORDER BY points DESC LIMIT 10')
            top_users = cursor.fetchall()

    if not top_users:
        await message.answer("Топ игроков пуст.")
        return

    response = "🏆 Топ игроков:\n"
    for i, (identifier, points) in enumerate(top_users, 1):
        if isinstance(identifier, int):
            display_name = f"Пользователь {identifier}"
        else:
            display_name = identifier if identifier else "Без имени"
        response += f"{i}. {display_name}: {points} очков\n"

    await message.answer(response)

@router.message(Command('about'))
async def about_handler(message: Message):
    about_text = """
<b>🤖 О боте "События Whites"</b>

<b>📌 Что это за бот?</b>
Это интерактивная игра, основанная на реальных событиях из жизни сообщества Whites. Каждый раз, когда вы используете команду /whites, вы попадаете в случайное событие из истории группы, которое может принести вам очки или забрать их.

<b>🎮 Как играть?</b>
1. Используйте команду /whites чтобы попасть в случайное событие
2. События могут быть как положительными (+ очки), так и отрицательными (- очки)
3. Следите за своим рейтингом с помощью /my_score
4. Соревнуйтесь с другими игроками через /top

<b>👨‍💻 Создатель:</b>
Бот разработан @chekistr для сообщества Whites с целью сохранения и интерактивного воспроизведения памятных моментов из истории группы.

<b>📅 Дата создания:</b>
2025 год

<b>ℹ️ Для связи:</b>
@chekistr

<b>📋 Доступные команды:</b>
/start - начать работу с ботом
/whites - попасть в случайное событие
/my_score - ваш текущий счет
/top - топ 10 игроков
/about - информация о боте

🎰 <b>Удачи в игре и приятных воспоминаний!</b> 🎰
"""

    await message.answer(about_text, parse_mode="HTML")

@router.message(Command('whites'))
async def whites_handler(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or ""
    current_time = time.time()

    if user_id in user_cooldowns:
        last_used = user_cooldowns[user_id]
        elapsed_time = current_time - last_used

        if elapsed_time < 900:
            remaining_time = int(900 - elapsed_time)
            minutes = remaining_time // 60
            seconds = remaining_time % 60
            await message.answer(f"⏰ Подождите {minutes} минут {seconds} секунд перед использованием команды /whites")
            return

    user_cooldowns[user_id] = current_time

    event = random.choice(events)
    text = event['text']
    image_url = event['image_url']
    points = event['points']

    new_score, actual_delta = update_score(user_id, username, points)

    caption = f"{text}\n\n"
    if actual_delta != points and points < 0:
        caption += f"Было списано только {abs(actual_delta)} из {abs(points)} очков\n"
    else:
        caption += f"Очки: {'+' if points > 0 else ''}{points}\n"
    caption += f"Всего очков: {new_score}"

    await bot.send_photo(
        chat_id=message.chat.id,
        photo=image_url,
        caption=caption
    )


@router.message()
async def handle_other_messages(message: Message):
    pass


async def main():
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
