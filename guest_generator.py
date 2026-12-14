# -*- coding: utf-8 -*-
"""
JXE BR RANK GLORY — Guest Account Generator
Combined from main.py registration/login flow with AccountGenerator interface.
"""

import base64
import hashlib
import hmac
import json
import os
import random
import re
import socket
import string
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(CURRENT_DIR, "accounts.json")
ACCOUNTS_TXT_FILE = os.path.join(CURRENT_DIR, "accounts.txt")
DEVICES_FILE = os.path.join(CURRENT_DIR, "devices.json")
_FILE_LOCK = threading.Lock()


class Config:
    ACCOUNTS_FILE = ACCOUNTS_FILE
    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

    AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

    APP_ID = 100067
    RELEASE_VER = "OB55"
    GAME_VERSION = "1.132.21"
    GAME_VERSION_CODE = "2019121229"
    GA_SV = "1789535859"
    UNITY_VERSION = "2018.4.12f1"

    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"

    REQUEST_DELAY = 2.0

    REGION_LANG = {
        "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
        "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
        "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en",
    }

    BRAND = "JXE"
    PASSWORD_PREFIX = "JXE"
    NICK_PREFIX = "JXE"


_COOKIE_POOL = [
    "datadome=y23Z3X17pgkMHEt5zY8dqxC6BIf7WJMgC0RXNbqifHT7t9zajKe_hegFb1Ie9_7JixXpz7FRGVodOn~mWPk_NrqIIhUOXDYqKOahzoRQcyEy77GWEMcdA9_MqPJeM5qv",
    "datadome=oYpIhVco_RFvLHe_T9KFd5wuY0gcQuNfrlt4rHJY5QOkwv4TGt8gPMK32MbHuBdzJyfXnXlfzNZT_2tHr2kys8AMYT2~T71QP1S78_7Pdx4JLOXdSrflPT6cOX2vsyJh",
    "datadome=xJ8LmPnQvRtYbKc2dWfGhS4eZa9iUjM3oXpN6qT1vR7yL5kC8mB0nD4fH2gE6aJ",
]

_DEVICES = [
    "SM-S918B", "SM-S908B", "SM-S928B", "SM-S921B", "SM-S911B",
    "OnePlus 11", "OnePlus 10 Pro", "Pixel 7 Pro", "Pixel 7", "iQOO 11",
]
_LANGS = ["en", "hi", "bn"]
_SUP_MAP = {
    "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
    "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
}

_FIELD_22 = bytes.fromhex(
    "4747524501010100620200001052aa0d669c6a368f08338060d2ee0690053af84a41edcd3558556ec10f24f4"
    "6c93ac64ca41a16732c46a2cb071246a79b8929032f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e"
    "1a0d80819fef8aabf03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb8ffc0517"
    "ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdbd66534d5a061359cdfd1fb680cd37918"
    "df9fdb3cf7d80067b0a3506c90063cf62b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821"
    "be800883abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe2ec41ceb880cd862"
    "49eb71693f79f0bccf9e590c3fae12519fe08c7a1905d0927690109e0df28574bb14847225db1a59230e6662"
    "ed7730e15ff9a6c815cb41b420edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f74862f82c21d6694bac53f8ce"
    "80312a30068a6276a641c19b11d0305c6fe2f531ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d"
    "4171e38f9ac0b173f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86c976591a"
    "9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc675936391312f688f89627845df222a91156"
    "555225be36f9714a0ba50246d0f003bda3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c143965"
    "44a930b98ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4629612287d4ee3ec"
    "5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe5d4872b2e98e651510c971667f3aca8b59f3e9d5"
    "0e43"
)

_XOR_KS = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _varint(n: int) -> bytes:
    if n < 0:
        return b""
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _field(fn: int, v: Any) -> bytes:
    if isinstance(v, int):
        return _varint((fn << 3) | 0) + _varint(v)
    if isinstance(v, (str, bytes)):
        ev = v.encode("utf-8") if isinstance(v, str) else v
        return _varint((fn << 3) | 2) + _varint(len(ev)) + ev
    return b""


def _build_proto(d: Dict[int, Any]) -> bytes:
    return b"".join(_field(k, v) for k, v in d.items())


def _decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def _decode_pb(data: bytes) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = _decode_varint(data, offset)
        if tag is None:
            break
        wt = tag & 7
        fn = str(tag >> 3)
        if wt == 0:
            v, offset = _decode_varint(data, offset)
            result[fn] = {"type": "int", "data": v}
        elif wt == 2:
            ln, offset = _decode_varint(data, offset)
            if ln is None or offset + ln > len(data):
                break
            vb = data[offset:offset + ln]
            offset += ln
            try:
                result[fn] = {"type": "str", "data": vb.decode("utf-8")}
            except Exception:
                result[fn] = {"type": "bytes", "data": vb}
        else:
            break
    return result


def _aes_encrypt(plain_bytes: bytes, key: Optional[bytes] = None, iv: Optional[bytes] = None) -> bytes:
    k = key if key is not None else Config.AES_KEY
    v = iv if iv is not None else Config.AES_IV
    return AES.new(k, AES.MODE_CBC, v).encrypt(pad(plain_bytes, AES.block_size))


def _sign(payload: str) -> str:
    return hmac.new(Config.API_SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


def generate_random_name(prefix: str = "JXE") -> str:
    clean = (prefix or "JXE").strip().rstrip("_")
    digits = "".join(random.choices(string.digits, k=5))
    return f"{clean}_{''.join(_SUP_MAP[d] for d in digits)}"


def generate_password(prefix: str = "JXE_") -> str:
    return (prefix or "JXE_") + "".join(random.choices(string.ascii_letters + string.digits, k=10))


def _ua() -> str:
    return (
        f"GarenaMSDK/4.0.44({random.choice(_DEVICES)} ;Android "
        f"{random.choice(['11', '12', '13', '14'])};{random.choice(_LANGS)};BD;"
        f"app 2.127.1 2019118047;)"
    )


def _field14(open_id: str) -> bytes:
    ob = open_id.encode("utf-8")
    return bytes([ob[i] ^ _XOR_KS[i % 32] for i in range(len(ob))])


def _major_login_proto(open_id: str, access_token: str, lang: str, region: str) -> bytes:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    model = random.choice(_DEVICES)
    android_ver = random.choice(["11", "12", "13", "14"])
    api_level = 30 + int(android_ver) - 11
    rand_ip = f"{random.randint(27, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    rand_ad = f"Google|{uuid.uuid4()}"
    reg = str(region or "BD").upper()

    if reg == "IND":
        client_ver = "1.134.21"
        os_str = f"Android OS {android_ver} / API-{api_level}"
        region_field = "IND"
    else:
        client_ver = Config.GAME_VERSION
        os_str = f"Android OS {android_ver} / API-{api_level} (SP1A.210812.016.C2)"
        region_field = "BD"

    fields: Dict[int, Any] = {
        3: now, 4: "free fire", 5: 1,
        7: client_ver, 8: os_str, 9: "Handheld",
        10: "WIFI", 11: "WIFI", 12: 1610, 13: 720, 14: "272",
        15: "ARM64 FP ASIMD AES | 5606 | 8",
        16: 7659, 17: "Adreno (TM) 610",
        18: "OpenGL ES 3.2 V@0615.98 (GIT@0c393b63cf, I94e2bd5684, 1746191168) (Date:05/02/25)",
        19: rand_ad, 20: rand_ip, 21: lang,
        22: open_id, 23: "4", 24: "Handheld", 25: model,
        26: region_field, 29: access_token, 30: 1,
        41: "WIFI", 42: "WIFI",
        57: "7428b253defc164018c604a1ebbfebdf",
        60: 105308, 61: 71075, 62: 2425, 64: 71203,
        65: 105308, 66: 71203, 67: 105308,
        73: 2, 74: "/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/lib/arm64",
        76: 1,
        77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/base.apk",
        78: 3, 79: 2, 81: "64", 83: "2019121229", 85: 3,
        86: "OpenGLES2", 87: 4095, 88: 4, 92: 10123,
        93: "android",
        94: "KqsHT/JBfwCTDMrgzKaDGNvGCbzfv1uZ2UygUeRU+Tgdrz78N42mIyaTLaKXIJ2Wx1WsVrUvLhxBcq2OO0dMoVwxYeruFFxb/8ByahXQZzVgE5Vq",
        95: 111207,
        96: '{"cur_rate":[60,90,120],"support_etc2":false}',
        97: 1, 99: "4", 100: "4",
        104: 49863, 105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066",
        107: "1.7808b26c4b1c200c",
    }
    return _aes_encrypt(_build_proto(fields))


def build_login_and_data_payloads(
    access_token: str,
    open_id: str,
    platform: Any,
    game_version: str,
    lang_code: str = "en",
    region: str = "BD",
    client_ip: Optional[str] = None,
    device_id: Optional[str] = None,
    device_profile: Optional[Dict[str, Any]] = None,
) -> Tuple[bytes, bytes]:
    reg = str(region or "BD").upper()
    lang = lang_code or Config.REGION_LANG.get(reg, "en")
    enc_ml = _major_login_proto(str(open_id), str(access_token), lang, reg)
    return enc_ml, enc_ml


def _extract_key_iv(resp_bytes: bytes, offset: int = 0) -> Tuple[bytes, bytes]:
    try:
        buf = resp_bytes[offset:]
        pos = 0
        raw_fields: Dict[int, bytes] = {}
        while pos < len(buf):
            tag, pos = _decode_varint(buf, pos)
            if tag is None:
                break
            fn, wt = tag >> 3, tag & 7
            if wt == 0:
                _, pos = _decode_varint(buf, pos)
            elif wt == 2:
                ln, pos = _decode_varint(buf, pos)
                if ln is None or pos + ln > len(buf):
                    break
                raw_fields[fn] = buf[pos:pos + ln]
                pos += ln
            elif wt == 1:
                pos += 8
            elif wt == 5:
                pos += 4
            else:
                break
        for kf, vf in ((22, 23), (24, 25), (6, 7)):
            k = raw_fields.get(kf)
            v = raw_fields.get(vf)
            if isinstance(k, (bytes, bytearray)) and len(k) == 16 and isinstance(v, (bytes, bytearray)) and len(v) == 16:
                return bytes(k), bytes(v)
    except Exception:
        pass
    return Config.AES_KEY, Config.AES_IV


def _save_account(acc: Dict[str, Any], output_filename: Optional[str] = None) -> None:
    target_json = output_filename or Config.ACCOUNTS_FILE
    uid_s = str(acc["uid"]).strip()
    pwd_s = str(acc["password"]).strip()
    with _FILE_LOCK:
        data: List[Dict[str, Any]] = []
        if os.path.exists(target_json):
            try:
                with open(target_json, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, list):
                        data = loaded
            except Exception:
                data = []
        if not any(str(x.get("uid")) == uid_s for x in data):
            data.append(acc)
            tmp = target_json + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(tmp, target_json)

        existing_txt = set()
        if os.path.exists(ACCOUNTS_TXT_FILE):
            try:
                with open(ACCOUNTS_TXT_FILE, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            existing_txt.add(line.replace("|", ":").replace(",", ":").split(":")[0].split()[0].strip())
            except Exception:
                pass
        if uid_s not in existing_txt:
            with open(ACCOUNTS_TXT_FILE, "a", encoding="utf-8") as f:
                f.write(f"{uid_s}:{pwd_s}\n")


def _register_one_sync(region: str, lang: str, prefix: str = "JXE", custom_password: Optional[str] = None) -> Optional[Dict[str, Any]]:
    reg = str(region or "BD").upper()
    major_base = "https://loginbp.ggmainpugachev.com" if reg == "IND" else "https://loginbp.ppmainecoonghj.com"
    client_base = "https://clientbp.freefireind.in" if reg == "IND" else "https://clientbp.ppmainecoonghj.com"
    session = requests.Session()
    session.verify = False
    try:
        name = generate_random_name(prefix)
        password = custom_password or generate_password(f"{prefix}_")
        cookie = random.choice(_COOKIE_POOL)

        reg_payload = '{"app_id":100067,"client_type":2,"password":"%s","source":2}' % password
        h = {
            "Connection": "Keep-Alive",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/json; charset=utf-8",
            "Host": "100067.connect.garena.com",
            "User-Agent": _ua(),
            "Cookie": cookie,
            "Authorization": f"Signature {_sign(reg_payload)}",
        }
        r = session.post("https://100067.connect.garena.com/api/v2/oauth/guest:register", headers=h, data=reg_payload, timeout=15)
        if r.status_code == 429:
            print("[GEN-DBG] guest:register -> HTTP 429 (too many requests, waiting...)")
            time.sleep(2.5)
            return None
        if r.status_code != 200:
            print(f"[GEN-DBG] guest:register -> HTTP {r.status_code}: {r.text[:100]}")
            return None
        j = r.json()
        if j.get("code") != 0:
            print(f"[GEN-DBG] guest:register code={j.get('code')}: {str(j)[:100]}")
            return None
        uid = j["data"]["uid"]

        hx = "0123456789abcdef"
        device_id = (
            "02-"
            + "".join(random.choice(hx) for _ in range(8)) + "-"
            + "".join(random.choice(hx) for _ in range(4)) + "-"
            + "".join(random.choice(hx) for _ in range(4)) + "-"
            + "".join(random.choice(hx) for _ in range(4)) + "-"
            + "".join(random.choice(hx) for _ in range(12))
        )
        tok_payload = (
            '{"client_id":100067,"client_secret":"%s","client_type":2,'
            '"device_id":"%s","password":"%s","response_type":"token","uid":%s}'
        ) % (Config.API_HEX_KEY, device_id, password, uid)
        th = dict(h)
        th["Authorization"] = f"Signature {_sign(tok_payload)}"
        th["Cookie"] = random.choice(_COOKIE_POOL)
        r = session.post("https://100067.connect.garena.com/api/v2/oauth/guest/token:grant", headers=th, data=tok_payload, timeout=15)
        if r.status_code != 200:
            print(f"[GEN-DBG] token:grant -> HTTP {r.status_code}")
            return None
        tj = r.json()
        if tj.get("code") != 0:
            print(f"[GEN-DBG] token:grant code={tj.get('code')}")
            return None
        access_token = tj["data"]["access_token"]
        open_id = tj["data"]["open_id"]

        mh = {
            "Host": major_base.replace("https://", ""),
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": Config.GA_SV,
            "Authorization": f"Bearer {access_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": Config.RELEASE_VER,
            "Content-Type": "application/octet-stream",
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        proto = _build_proto({
            1: name, 2: access_token, 3: open_id,
            5: 102000007, 6: 4, 7: 1, 13: 1,
            14: _field14(open_id), 15: lang, 16: 1, 22: _FIELD_22,
        })
        r = session.post(f"{major_base}/MajorRegister", headers=mh, data=_aes_encrypt(proto), timeout=15)
        if r.status_code != 200:
            print(f"[GEN-DBG] MajorRegister -> HTTP {r.status_code}")
            return None

        enc_login = _major_login_proto(open_id, access_token, lang, reg)
        r = session.post(f"{major_base}/MajorLogin", headers=mh, data=enc_login, timeout=15)
        if r.status_code != 200 or not r.content or len(r.content) < 20:
            print(f"[GEN-DBG] MajorLogin -> HTTP {r.status_code}, len={len(r.content)}")
            return None
        body = r.content

        best = None
        best_score = -1
        best_off = 0
        for off in [0, 64, 48, 32, 80, 16, 128, 8]:
            if off >= len(body):
                continue
            cand = _decode_pb(body[off:])
            if not cand:
                continue
            score = len(cand) + (100 if "8" in cand else 0) + (50 if "10" in cand else 0)
            if score > best_score:
                best, best_score, best_off = cand, score, off
            if "8" in cand and "10" in cand:
                break
        if not best:
            print("[GEN-DBG] MajorLogin -> protobuf decode failed")
            return None

        jwt_val = best.get("8", {}).get("data") if "8" in best else None
        if isinstance(jwt_val, bytes):
            jwt_val = jwt_val.decode("utf-8", errors="ignore")
        if not jwt_val:
            m = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", body)
            if m:
                jwt_val = m.group(0).decode("utf-8", errors="ignore")
        if not jwt_val:
            print("[GEN-DBG] MajorLogin -> JWT token missing")
            return None

        acc_id_v = best.get("1", {}).get("data") if "1" in best else None
        server_url_v = best.get("10", {}).get("data") if "10" in best else None
        server_time_v = best.get("21", {}).get("data") if "21" in best else None
        if isinstance(server_url_v, bytes):
            server_url_v = server_url_v.decode("utf-8", errors="ignore")
        if not acc_id_v:
            try:
                pb = jwt_val.split(".")[1]
                dj = json.loads(base64.urlsafe_b64decode(pb + "=" * (-len(pb) % 4)))
                acc_id_v = dj.get("account_id") or dj.get("external_id") or dj.get("uid")
            except Exception:
                pass
        if not acc_id_v:
            print("[GEN-DBG] MajorLogin -> account_id missing")
            return None

        ak, iv = _extract_key_iv(body, best_off)
        surl = str(server_url_v) if server_url_v else client_base
        if not surl.startswith(("http://", "https://")):
            surl = "https://" + surl
        surl = surl.rstrip("/")

        level, exp, likes = 2, 48, 0
        func_addrs = "202.81.106.94:39699"
        info_addrs = "202.81.106.13:39801"
        try:
            ld_headers = dict(mh)
            ld_headers["Host"] = surl.replace("https://", "").replace("http://", "").split("/")[0]
            ld_headers["Authorization"] = f"Bearer {jwt_val}"
            r2 = session.post(f"{surl}/GetLoginData", headers=ld_headers, data=enc_login, timeout=12)
            if r2.status_code == 200 and r2.content and len(r2.content) > 10:
                for off in [0, 64, 48, 32, 80, 16]:
                    if off >= len(r2.content):
                        continue
                    ld = _decode_pb(r2.content[off:])
                    if ld and len(ld) >= 3:
                        def _gf(k: int, d: Any = None) -> Any:
                            v = ld.get(str(k))
                            return v["data"] if isinstance(v, dict) and "data" in v else d
                        lv = _gf(6)
                        ex = _gf(7)
                        lk = _gf(8)
                        fa = _gf(14)
                        ia = _gf(32)
                        if lv:
                            level = int(lv)
                        if ex:
                            exp = int(ex)
                        if lk:
                            likes = int(lk)
                        if fa:
                            func_addrs = str(fa)
                        if ia:
                            info_addrs = str(ia)
                        break
        except Exception:
            pass

        return {
            "uid": int(uid),
            "password": password,
            "account_id": str(acc_id_v),
            "name": name,
            "region": reg,
            "jwt_token": jwt_val,
            "server_url": surl,
            "functional_addrs": func_addrs,
            "informational_addrs": info_addrs,
            "access_token": access_token,
            "aes_ak": ak.hex() if isinstance(ak, (bytes, bytearray)) else "",
            "iv_i": iv.hex() if isinstance(iv, (bytes, bytearray)) else "",
            "server_time": int(server_time_v) if (server_time_v and str(server_time_v).isdigit()) else int(time.time()),
            "level": level,
            "exp": exp,
            "likes": likes,
            "status": "ACTIVE",
            "date_created": now_str(),
        }
    except Exception as e:
        print(f"[GEN-DBG] exception: {e}")
        return None
    finally:
        try:
            session.close()
        except Exception:
            pass


class AccountGenerator:
    @classmethod
    def create_one(
        cls,
        region: str = "BD",
        prefix: str = "JXE",
        session: Optional[requests.Session] = None,
        custom_password: Optional[str] = None,
        output_filename: Optional[str] = None,
        active_mode: bool = True,
    ) -> Optional[Dict[str, Any]]:
        reg = str(region or "BD").upper()
        lang = Config.REGION_LANG.get(reg, "en")
        for _ in range(2):
            acc = _register_one_sync(reg, lang, prefix=prefix, custom_password=custom_password)
            if acc:
                _save_account(acc, output_filename=output_filename)
                return acc
            time.sleep(Config.REQUEST_DELAY)
        return None

    @classmethod
    def generate_batch(
        cls,
        count: int = 4,
        region: str = "BD",
        prefix: str = "JXE",
        active_mode: bool = True,
        callback=None,
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        cb_lock = threading.Lock()
        reg = str(region or "BD").upper()
        lang = Config.REGION_LANG.get(reg, "en")

        def _emit(msg: str) -> None:
            if callback:
                with cb_lock:
                    callback(msg)

        _emit(f"Initializing JXE {'Active' if active_mode else 'Non-Active'} Guest Generation ({count} accounts, Region: {reg})...")

        def _worker(idx: int) -> Optional[Dict[str, Any]]:
            if idx > 1:
                time.sleep((idx - 1) * Config.REQUEST_DELAY)
            _emit(f"[Account {idx}/{count}] Generating guest credentials ({prefix}_)...")
            acc = _register_one_sync(reg, lang, prefix=prefix)
            if acc:
                _save_account(acc)
                _emit(f"[OK] [Account {idx}/{count}] Created: {acc['name']} | UID: {acc['uid']}")
                return acc
            _emit(f"[WARN] [Account {idx}/{count}] Generation failed, retrying...")
            time.sleep(Config.REQUEST_DELAY)
            retry_acc = _register_one_sync(reg, lang, prefix=prefix)
            if retry_acc:
                _save_account(retry_acc)
                _emit(f"[OK] [Account {idx}/{count}] Created: {retry_acc['name']} | UID: {retry_acc['uid']}")
                return retry_acc
            return None

        with ThreadPoolExecutor(max_workers=min(max(1, count), 2)) as pool:
            futures = [pool.submit(_worker, i) for i in range(1, count + 1)]
            for fut in as_completed(futures):
                acc = fut.result()
                if acc:
                    results.append(acc)

        _emit(f"Generated {len(results)}/{count} JXE accounts successfully.")
        return results


if __name__ == "__main__":
    res = AccountGenerator.generate_batch(count=4, region="BD", prefix="JXE", callback=lambda m: print(f"[*] {m}"))
    print(f"Total generated: {len(res)}")