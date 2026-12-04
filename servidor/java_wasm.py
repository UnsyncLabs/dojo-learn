# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Pin the Java Arena engine, excluding site content and optional libraries."""

import threading
from pathlib import Path

from servidor import wasm_assets
from servidor.paths import data_dir

VERSION = "d3fbe3cc1dee8909456d31de492236755725015e"
BASE_URL = f"https://raw.githubusercontent.com/AntonyPerez0/Java-Arena/{VERSION}/"
RUNNER_PREFIX = f"/runner/java-wasm/{VERSION}/"
ASSETS = {
    "LICENSE": (1615, "4ef3901dea5df3c8a04daea925c0869f941a897efe4efae2244d4a3c55357e7e"),
    "engine/dist/compiler/java-base-sdk.bin": (1647239, "a89c70353e029228c9e4e59fb3b67d2fe8e8801d21ffae6704d55ac7fb6dbb3f"),
    "engine/dist/compiler/javac-host.mjs": (9779, "c5381df0f73478df1d8130f69ccc8b53e1142db8641176fed683ded3e2b205bc"),
    "engine/dist/compiler/javac.wasm": (2713920, "a71e3431bbc1ec348dae6901a1717fe72c3da059eef223fc3a43d22859a92329"),
    "engine/dist/compiler/javac.wasm-runtime.js": (13936, "bd103f277be99fd2f3ffc0248b3558e6c2c85a44902bfeef042c6bedcf0b2c63"),
    "engine/dist/compiler/licenses/OpenJDK-ASSEMBLY_EXCEPTION.txt": (1514, "75292f03bf23d3db7c985aecc191029b93883200721ed23ed34a2e601463df33"),
    "engine/dist/compiler/licenses/OpenJDK-LICENSE.txt": (19274, "4b9abebc4338048a7c2dc184e9f800deb349366bdf28eb23c2677a77b4c87726"),
    "engine/dist/compiler/licenses/README.txt": (1444, "774c82b07d68797c7ca13445ba1b7560ca3402dbfa5ad7fb69d84a81669a3e2f"),
    "engine/dist/compiler/licenses/TeaVM-LICENSE.txt": (11358, "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"),
    "engine/dist/compiler/licenses/TeaVM-NOTICE.txt": (493, "6c2b3372a6beee7fbaad482248ac0f5ad2b099d92ff2a528c04261cc9c0636f4"),
    "engine/dist/compiler/licenses/jzlib-LICENSE.txt": (1639, "9aa93e9bc58ae423a9e6476f608ee8f46063f5679e3bac0bc55f2f4b10d243ee"),
    "engine/dist/runner/jdk.zip": (10569830, "3b52cf6cc4a29cdfe60d00a688fe443b9747021db17f4bc6360dadc66dd529c5"),
    "engine/dist/runner/licenses/OpenJDK-java.base/ADDITIONAL_LICENSE_INFO": (2114, "a69bce275ba7a3570af6579cb0f55682cd75fedfcd49e0e8e9022270c447c916"),
    "engine/dist/runner/licenses/OpenJDK-java.base/ASSEMBLY_EXCEPTION": (1514, "75292f03bf23d3db7c985aecc191029b93883200721ed23ed34a2e601463df33"),
    "engine/dist/runner/licenses/OpenJDK-java.base/LICENSE": (19274, "4b9abebc4338048a7c2dc184e9f800deb349366bdf28eb23c2677a77b4c87726"),
    "engine/dist/runner/licenses/OpenJDK-java.base/aes.md": (1444, "45c6d4da48325edfbff3dcf71c704e504c057904435ed23c6d57046d551eb69d"),
    "engine/dist/runner/licenses/OpenJDK-java.base/asm.md": (1582, "683be15695bd248272d60f5b7fbe5e126a935ea6bf231a624a9aa164733e1d1d"),
    "engine/dist/runner/licenses/OpenJDK-java.base/c-libutl.md": (1556, "bef40679922d6fdfb7e4ddb223ad6722300f6054ba737bbf6188d60fcec517f9"),
    "engine/dist/runner/licenses/OpenJDK-java.base/cldr.md": (9601, "19515e14a240e022640e95b61b5095127fa9690755950b4a2b0a02e783e08163"),
    "engine/dist/runner/licenses/OpenJDK-java.base/icu.md": (30197, "1bf28459c6e0af9f3429f4f8becd1668d6544055f8df240277456bc4b3d8a752"),
    "engine/dist/runner/licenses/OpenJDK-java.base/public_suffix.md": (17783, "d7818e02ebfc4e5cd82613e003e7ba6be2e9d5949ea4aa0ba88d4d2f7ca69999"),
    "engine/dist/runner/licenses/OpenJDK-java.base/siphash.md": (8256, "5a792b5a74ad2a5f3d6a7ad8b7a841116e58a772c18bc6e392320a365b222c76"),
    "engine/dist/runner/licenses/OpenJDK-java.base/unicode.md": (9078, "6f72f10d166b2c2e8a395e03e734c5afc852b59aeca73ced124f6b9c96268d53"),
    "engine/dist/runner/licenses/OpenJDK-java.base/zlib.md": (1010, "809b62ba648e02302f7d9ea6b6886c10d5253ac86ad528038a50c73eada5fce2"),
    "engine/dist/runner/licenses/Ristretto-LICENSE-APACHE.txt": (9723, "62c7a1e35f56406896d7aa7ca52d0cc0d272ac022b5d2796e7d6905db8a3636a"),
    "engine/dist/runner/licenses/Ristretto-LICENSE-MIT.txt": (1077, "d44fc70eebad4f87fa514dc4c0361970b776dbc51e1750be24376b70f6ae5c5c"),
    "engine/dist/runner/licenses/THIRD_PARTY_LICENSES.txt": (1296256, "24d770c21176e4390577f3dfa39061124f9c225a44e20782005faf200f4b0d10"),
    "engine/dist/runner/runner-host.mjs": (11386, "2ac3437793dc939c14f75286ae23bfed806c96f80fdec80a144132fac2636234"),
    "engine/dist/runner/runner.core.wasm": (7793788, "d5f31ea2856dd255a1c12c935b953f6c6912d43f78a91d034cd46e0bfbda2db5"),
    "engine/dist/runner/runner.core2.wasm": (1089, "c473092805a4a7ee4290139e9ac71c5d8e23cfd195e445cd5e606fd987c80ff4"),
    "engine/dist/runner/runner.core3.wasm": (495, "dfc7ad43bbd16ac21e18736e15d2b76417c8d38b5f79d355511c45f34d72ba88"),
    "engine/dist/runner/runner.js": (830749, "8e9a101e9255ffffddfe91116252904e254209cd0bfdfad39bf14f6817fe0d39"),
    "engine/dist/runner/wasi-host.mjs": (15030, "46f31df4dcd134b423009dcc2cec873e646c914dba831e962c1fc884e572990d"),
}
_download_lock = threading.Lock()


def cache_dir():
    return data_dir() / "java-wasm" / VERSION


def cached(root: Path | None = None) -> bool:
    root = cache_dir() if root is None else root
    return all(wasm_assets.verified(root / name, receipt) for name, receipt in ASSETS.items())


def download():
    wasm_assets.download(cache_dir(), BASE_URL, ASSETS, _download_lock)


def remove():
    with _download_lock:
        wasm_assets.remove_cache(cache_dir().parent)
