#!/usr/bin/env python3
"""
Seed data — 52 Perangkat Daerah Kabupaten Aceh Tengah.
Sumber: SK Bupati Aceh Tengah, 2026.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import OPD, User

OPD_ALL = [
    # — Sekretariat —
    {'kode': 'SETDA',     'nama': 'Sekretaris Daerah'},
    {'kode': 'SETDPRK',   'nama': 'Sekretariat DPRK'},
    {'kode': 'SETBMA',    'nama': 'Sekretariat Baitul Mal'},
    {'kode': 'SETMAG',    'nama': 'Sekretariat Majelis Adat Gayo'},
    {'kode': 'SETMPD',    'nama': 'Sekretariat Majelis Pendidikan Daerah'},
    {'kode': 'SETMPU',    'nama': 'Sekretariat Majelis Permusyawaratan Ulama'},

    # — Dinas —
    {'kode': 'DISDIKBUD', 'nama': 'Dinas Pendidikan dan Kebudayaan'},
    {'kode': 'DISDIKDAY', 'nama': 'Dinas Pendidikan Dayah'},
    {'kode': 'DISKES',    'nama': 'Dinas Kesehatan'},
    {'kode': 'DISSOS',    'nama': 'Dinas Sosial'},
    {'kode': 'DISDUKCAPIL','nama': 'Dinas Kependudukan dan Pencatatan Sipil'},
    {'kode': 'DISHUB',    'nama': 'Dinas Perhubungan'},
    {'kode': 'DISKOMINFO','nama': 'Dinas Komunikasi dan Informatika'},
    {'kode': 'DISKUKM',   'nama': 'Dinas Koperasi dan UKM'},
    {'kode': 'DISNAKER',  'nama': 'Dinas Transmigrasi dan Tenaga Kerja'},
    {'kode': 'DISPERIKAN','nama': 'Dinas Perikanan'},
    {'kode': 'DISPERBUN', 'nama': 'Dinas Perkebunan'},
    {'kode': 'DISTAN',    'nama': 'Dinas Pertanian'},
    {'kode': 'DISPERDAG', 'nama': 'Dinas Perdagangan'},
    {'kode': 'DISPERPUS', 'nama': 'Dinas Perpustakaan dan Kearsipan'},
    {'kode': 'DISPAR',    'nama': 'Dinas Pariwisata'},
    {'kode': 'DISPORA',   'nama': 'Dinas Pemuda dan Olahraga'},
    {'kode': 'DISPMK',    'nama': 'Dinas Pemberdayaan Masyarakat dan Kampung'},
    {'kode': 'DISPERUM',  'nama': 'Dinas Perumahan dan Permukiman'},
    {'kode': 'DISPUPR',   'nama': 'Dinas Pekerjaan Umum dan Penataan Ruang'},
    {'kode': 'DISLHK',    'nama': 'Dinas Lingkungan Hidup'},
    {'kode': 'DISPANGAN', 'nama': 'Dinas Pangan'},
    {'kode': 'DISKBPPPA', 'nama': 'Dinas Keluarga Berencana PPPA'},
    {'kode': 'DISSYARIAH','nama': 'Dinas Syari\'at Islam'},
    {'kode': 'DISPMTSP',  'nama': 'Dinas Penanaman Modal dan Perizinan Terpadu Satu Pintu'},
    {'kode': 'DISPERTAN', 'nama': 'Dinas Pertanahan'},

    # — Badan —
    {'kode': 'BKPSDM',    'nama': 'Badan Kepegawaian dan Pengembangan SDM'},
    {'kode': 'KESBANGPOL','nama': 'Badan Kesatuan Bangsa dan Politik'},
    {'kode': 'BPBD',      'nama': 'Badan Penanggulangan Bencana Daerah'},
    {'kode': 'BPK',       'nama': 'Badan Pengelolaan Keuangan'},
    {'kode': 'BAPPEDA',   'nama': 'Badan Perencanaan Pembangunan Daerah'},

    # — Lembaga Lain —
    {'kode': 'INSPEKTORAT','nama': 'Inspektorat'},
    {'kode': 'SATPOLPP',  'nama': 'Satuan Polisi Pamong Praja dan Wilayatul Hisbah'},

    # — Kecamatan —
    {'kode': 'KEC-ATULINTANG',  'nama': 'Kecamatan Atu Lintang'},
    {'kode': 'KEC-BEBESEN',     'nama': 'Kecamatan Bebesen'},
    {'kode': 'KEC-BIES',        'nama': 'Kecamatan Bies'},
    {'kode': 'KEC-BINTANG',     'nama': 'Kecamatan Bintang'},
    {'kode': 'KEC-CELALA',      'nama': 'Kecamatan Celala'},
    {'kode': 'KEC-JAGONG',      'nama': 'Kecamatan Jagong Jeget'},
    {'kode': 'KEC-KEBAYAKAN',   'nama': 'Kecamatan Kebayakan'},
    {'kode': 'KEC-KETOL',       'nama': 'Kecamatan Ketol'},
    {'kode': 'KEC-KUTEPANANG',  'nama': 'Kecamatan Kute Panang'},
    {'kode': 'KEC-LINGE',       'nama': 'Kecamatan Linge'},
    {'kode': 'KEC-LUTTAWAR',    'nama': 'Kecamatan Lut Tawar'},
    {'kode': 'KEC-PEGASING',    'nama': 'Kecamatan Pegasing'},
    {'kode': 'KEC-RUSIP',       'nama': 'Kecamatan Rusip Antara'},
    {'kode': 'KEC-SILIHNARA',   'nama': 'Kecamatan Silih Nara'},
]


def seed():
    app = create_app('development')

    with app.app_context():
        db.create_all()
        print('✓ Tabel database dibuat')

        # Seed 52 OPD
        count = 0
        for data in OPD_ALL:
            existing = OPD.query.filter_by(kode=data['kode']).first()
            if not existing:
                opd = OPD(
                    kode=data['kode'],
                    nama=data['nama'],
                    aktif=True,
                )
                db.session.add(opd)
                count += 1
                print(f'  ➕ {data["kode"]}: {data["nama"]}')

        db.session.commit()
        print(f'\n✓ {count} OPD baru ditambahkan ({len(OPD_ALL)} total)')

        # Super admin
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@acehtengahkab.go.id',
                role='super_admin',
                aktif=True,
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('✓ Super admin: admin / admin123')
        else:
            print('• Super admin sudah ada')

        print('\n✅ Siap!')
        print(f'   OPD: {OPD.query.count()}')
        print(f'   User: {User.query.count()}')


if __name__ == '__main__':
    seed()
