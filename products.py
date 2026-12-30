from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    nama: str
    harga: int
    gambar: str
    satuan: str = "unit"
    sewa: bool = True
    isi: tuple["Product", ...] = ()

    @property
    def rincian(self) -> str:
        return " + ".join(item.nama for item in self.isi)


# Tarif satuan dari halaman 2 usulan Harapan 2. Urutan mengikuti Beranda.
PRODUCTS = [
    Product("sapu", "Sapu", 8_000, "sapu.jpg"),
    Product("pengki", "Sapu dan Pengki", 12_000, "pengki.jpg", "set"),
    Product("pedal10", "Tempat Sampah Pedal 10 Liter", 15_000, "pedal10.jpg"),
    Product("pedal20", "Tempat Sampah Pedal 20 Liter", 25_000, "pedal20.jpg"),
    Product("bluetooth", "Lampu Pintar Bluetooth", 15_000, "bluetooth.jpg"),
    Product("wifi", "Lampu Pintar Wi-Fi", 25_000, "wifi.jpg"),
    Product("setrika", "Setrika", 25_000, "setrika.jpg"),
    Product("pengering", "Pengering Rambut", 25_000, "pengering.jpg"),
    # Tarif sementara, asumsi modal Rp40.000 kembali dalam 5 bulan sewa sebelum biaya.
    Product("laundry", "Keranjang Pakaian Kotor", 8_000, "laundry.png"),
    Product("teko", "Teko Listrik", 20_000, "teko.jpg"),
    Product("telur", "Pengukus Telur", 25_000, "telur.jpg"),
    Product("nasi", "Magic Com Mini", 25_000, "nasi.jpg"),
    Product("panci", "Panci Listrik Multifungsi", 20_000, "panci.jpg"),
    Product(
        "plastik50",
        "Plastik Sampah 50 × 60 cm",
        15_000,
        "plastik.jpg",
        "kemasan",
        False,
    ),
    Product(
        "plastik70",
        "Plastik Sampah 70 × 90 cm",
        15_000,
        "plastik.jpg",
        "kemasan",
        False,
    ),
]
BY_ID = {product.id: product for product in PRODUCTS}


def paket(key: str, nama: str, harga: int, *items: str) -> Product:
    isi = tuple(BY_ID[item] for item in items)
    return Product(key, f"Paket {nama}", harga, "", "paket", isi=isi)


BUNDLES = [
    paket(
        "kebersihan_komplit",
        "Kebersihan Komplit",
        32_000,
        "pedal10",
        "pengki",
        "laundry",
    ),
    paket("perawatan_pakaian", "Perawatan Pakaian", 31_000, "setrika", "laundry"),
    paket("kamar_praktis", "Kamar Praktis", 30_000, "pengki", "laundry", "bluetooth"),
    paket(
        "kamar_praktis_plus", "Kamar Praktis Plus", 40_000, "pengki", "laundry", "wifi"
    ),
    paket("kebersihan", "Kebersihan", 25_000, "pedal10", "pengki"),
    paket("kebersihan_plus", "Kebersihan Plus", 35_000, "pedal20", "pengki"),
    paket("sarapan", "Sarapan", 40_000, "teko", "telur"),
    paket("memasak", "Memasak", 40_000, "nasi", "panci"),
    paket("kerja", "Persiapan Kerja", 40_000, "setrika", "pengering"),
]
BY_ID.update({bundle.id: bundle for bundle in BUNDLES})
