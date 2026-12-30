"""Daftar properti dan nomor kamar dari panduan operasional kost Karawang."""


def numbers(first: int, last: int) -> tuple[str, ...]:
    return tuple(str(i) for i in range(first, last + 1))


ROOMS = {
    "Asa Residence": numbers(1, 24) + ("25B", "26B"),
    "Asa Residence Taruno": numbers(101, 117) + numbers(201, 215),
    "Cempaka": numbers(1, 16),
    "Harapan 1 (Ulekan)": numbers(101, 107) + numbers(201, 207),
    "Harapan 2 (Krajan)": numbers(1, 10),
    "Harapan 3 (Belakang Gudang)": numbers(1, 17),
    "Harapan Mandala": numbers(1, 22),
    "NB Grand Taruma": numbers(1, 5) + ("6A", "7A"),
    "Puri": numbers(1, 7),
    "Sirnabaya": numbers(1, 10),
}
