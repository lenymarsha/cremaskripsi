import json
import shutil

# Re-order references.bib and mendeley_library.ris strictly in the 1-26 sequence of Paper_JuTISI_Leny_Marshalina.docx

bibtex_entries = [
    # [1]
    """@article{bps_2024,
  author = {{Badan Pusat Statistik}},
  title = {Statistik Penyediaan Makanan dan Minuman 2023},
  journal = {Badan Pusat Statistik Indonesia},
  volume = {06100.2408},
  year = {2024},
  address = {Jakarta}
}""",
    # [2]
    """@book{sharda_2024,
  author = {Sharda, Ramesh and Delen, Dursun and Turban, Efraim},
  title = {Analytics, Data Science, & Artificial Intelligence: Systems for Decision Support},
  edition = {11th},
  publisher = {Pearson Education},
  address = {London, U.K.},
  year = {2024}
}""",
    # [3]
    """@book{few_2006,
  author = {Few, Stephen},
  title = {Information Dashboard Design: The Effective Visual Communication of Data},
  edition = {1st},
  publisher = {O'Reilly Media},
  address = {Sebastopol, CA},
  year = {2006}
}""",
    # [4]
    """@book{turban_2011,
  author = {Turban, Efraim and Sharda, Ramesh and Delen, Dursun},
  title = {Decision Support and Business Intelligence Systems},
  edition = {9th},
  publisher = {Pearson Education},
  address = {Boston, MA},
  year = {2011}
}""",
    # [5]
    """@book{kasavana_1990,
  author = {Kasavana, Michael L. and Smith, Donald I.},
  title = {Menu Engineering: A Practical Guide to Menu Analysis},
  edition = {2nd},
  publisher = {Hospitality Publications},
  address = {Lansing, MI},
  year = {1990}
}""",
    # [6]
    """@inproceedings{agrawal_1994,
  author = {Agrawal, Rakesh and Srikant, Ramakrishnan},
  title = {Fast algorithms for mining association rules},
  booktitle = {Proceedings of the 20th International Conference on Very Large Data Bases (VLDB'94)},
  pages = {487--499},
  address = {Santiago, Chile},
  year = {1994}
}""",
    # [7]
    """@book{kimball_2013,
  author = {Kimball, Ralph and Ross, Margy},
  title = {The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling},
  edition = {3rd},
  publisher = {John Wiley & Sons},
  address = {Indianapolis, IN},
  year = {2013}
}""",
    # [8]
    """@article{viano_2026,
  author = {Viano, Jason and Yolandha, Linda V. and Fernandez, Alvin A. R.},
  title = {Menu engineering for restaurant performance analysis with Business Intelligence},
  journal = {Journal of Software Engineering and Information Systems},
  volume = {1},
  number = {1},
  pages = {13--21},
  year = {2026},
  doi = {10.35889/jseis.v1i1.23}
}""",
    # [9]
    """@article{ivancsone_2022,
  author = {Ivancsóné Horváth, Melinda and Bencsik, Valéria and Borbély, Ákos},
  title = {Examining a menu on the basis of the Kasavana-Smith model in a Hungarian restaurant},
  journal = {Economica},
  volume = {13},
  number = {4},
  pages = {11--24},
  year = {2022},
  doi = {10.47282/economica/2022/13/4/12111}
}""",
    # [10]
    """@article{purwati_2023,
  author = {Purwati, Yuli and Karnila, Sari},
  title = {Strategi peningkatan penjualan produk menu kopi menggunakan algoritma Apriori},
  journal = {Jurnal Informatika dan Rekayasa Perangkat Lunak (JATIKA)},
  volume = {4},
  number = {1},
  pages = {88--97},
  year = {2023},
  doi = {10.33365/jatika.v4i1.2489}
}""",
    # [11]
    """@inproceedings{marselina_2023,
  author = {Marselina, Nia and Chandra, Yohan U. and Wardani, Dwi P. and Nugroho, Agung C.},
  title = {Sales analysis using Apriori algorithm in coffee shops in Indonesia},
  booktitle = {Proceedings of the 8th International Conference on Information Technology and Digital Applications (ICITDA 2023)},
  pages = {1--6},
  address = {Yogyakarta, Indonesia},
  year = {2023},
  doi = {10.1109/ICITDA60772.2023.10373408}
}""",
    # [12]
    """@article{ashari_2022,
  author = {Ashari, Ahmad and Sukarsa, I Made and Rusjayanthi, Ni Kadek D.},
  title = {Implementasi Market Basket Analysis dengan algoritma Apriori untuk rekomendasi bundling produk},
  journal = {Jurnal Ilmiah Merpati},
  volume = {10},
  number = {2},
  pages = {112--123},
  year = {2022},
  doi = {10.24843/JIM.2022.v10.i02.p05}
}""",
    # [13]
    """@article{saputra_2023,
  author = {Saputra, Benny and Tony, William},
  title = {Rancang bangun dashboard penjualan pada gerai kopi berbasis web menggunakan Streamlit},
  journal = {Jurnal Sistem Komputer dan Informatika (JSON)},
  volume = {5},
  number = {2},
  pages = {245--254},
  year = {2023},
  doi = {10.30865/json.v5i2.7102}
}""",
    # [14]
    """@article{malvin_2024,
  author = {Malvin, Michael},
  title = {Perancangan dashboard untuk visualisasi performa penjualan pada industri F&B menggunakan Python dan PostgreSQL},
  journal = {Jurnal Teknik Informatika dan Sistem Informasi (JUTISI)},
  volume = {10},
  number = {1},
  pages = {312--324},
  year = {2024},
  doi = {10.28932/jutisi.v10i1.7891}
}""",
    # [15]
    """@book{pressman_2020,
  author = {Pressman, Roger S. and Maxim, Bruce R.},
  title = {Software Engineering: A Practitioner's Approach},
  edition = {9th},
  publisher = {McGraw-Hill Education},
  address = {New York, NY},
  year = {2020}
}""",
    # [16]
    """@article{maryani_2022,
  author = {Maryani, Ika and Prasetio, Rio T. and Hidayat, Nurul},
  title = {Comparison of the system development life cycle on prototyping and waterfall method on cafe Point of Sales information systems},
  journal = {Jurnal Mantik},
  volume = {6},
  number = {2},
  pages = {2012--2020},
  year = {2022}
}""",
    # [17]
    """@misc{iso_5807_1985,
  author = {{International Organization for Standardization}},
  title = {Information Processing: Documentation Symbols and Conventions for Data, Program and System Flowcharts, Program Network Charts and System Resources Charts},
  howpublished = {International Standard ISO 5807:1985},
  year = {1985},
  address = {Geneva, Switzerland}
}""",
    # [18]
    """@misc{python_2026,
  author = {{Python Software Foundation}},
  title = {Python 3.12 Documentation: The Python Standard Library},
  year = {2026},
  url = {https://docs.python.org/3/}
}""",
    # [19]
    """@misc{pandas_2026,
  author = {{The pandas Development Team}},
  title = {pandas: Powerful Python data analysis toolkit},
  year = {2026},
  url = {https://pandas.pydata.org/pandas-docs/stable/}
}""",
    # [20]
    """@misc{postgresql_2026,
  author = {{The PostgreSQL Global Development Group}},
  title = {PostgreSQL 16.2 Documentation},
  year = {2026},
  url = {https://www.postgresql.org/docs/16/}
}""",
    # [21]
    """@misc{streamlit_2026,
  author = {{Streamlit Inc.}},
  title = {Streamlit documentation: The fastest way to build and share data apps},
  year = {2026},
  url = {https://docs.streamlit.io/}
}""",
    # [22]
    """@misc{plotly_2026,
  author = {{Plotly Technologies Inc.}},
  title = {Plotly Open Source Graphing Library for Python},
  year = {2026},
  url = {https://plotly.com/python/}
}""",
    # [23]
    """@inproceedings{kaur_2016,
  author = {Kaur, Manpreet and Kang, Shivani},
  title = {Market Basket Analysis: Identify the changing trends of market data using association rule mining},
  booktitle = {Proceedings of the 2016 International Conference on Computing for Sustainable Global Development (INDIACom)},
  pages = {2356--2361},
  address = {New Delhi, India},
  year = {2016}
}""",
    # [24]
    """@inproceedings{brin_1997,
  author = {Brin, Sergey and Motwani, Rajeev and Ullman, Jeffrey D. and Tsur, Shalom},
  title = {Dynamic itemset counting and implication rules for market basket data},
  booktitle = {Proceedings of the 1997 ACM SIGMOD International Conference on Management of Data (SIGMOD'97)},
  pages = {255--264},
  address = {Tucson, AZ},
  year = {1997},
  doi = {10.1145/253260.253325}
}""",
    # [25]
    """@book{mckinney_2022,
  author = {McKinney, Wes},
  title = {Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter},
  edition = {3rd},
  publisher = {O'Reilly Media},
  address = {Sebastopol, CA},
  year = {2022}
}""",
    # [26]
    """@book{connolly_2015,
  author = {Connolly, Thomas M. and Begg, Carolyn E.},
  title = {Database Systems: A Practical Approach to Design, Implementation, and Management},
  edition = {6th},
  publisher = {Pearson Education},
  address = {Boston, MA},
  year = {2015}
}"""
]

# Write references.bib
bib_content = "\n\n".join(bibtex_entries) + "\n"
with open("references.bib", "w", encoding="utf-8") as f:
    f.write(bib_content)

# Copy to OneDrive
shutil.copyfile("references.bib", r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\references.bib")
print("references.bib successfully updated and synced!")

# Generate RIS file
ris_entries = [
    # [1]
    """TY  - RPRT
AU  - Badan Pusat Statistik
TI  - Statistik Penyediaan Makanan dan Minuman 2023
PB  - Badan Pusat Statistik Indonesia
CY  - Jakarta
PY  - 2024
M1  - 06100.2408
ER  - """,
    # [2]
    """TY  - BOOK
AU  - Sharda, Ramesh
AU  - Delen, Dursun
AU  - Turban, Efraim
TI  - Analytics, Data Science, & Artificial Intelligence: Systems for Decision Support
ET  - 11th
PB  - Pearson Education
CY  - London, U.K.
PY  - 2024
ER  - """,
    # [3]
    """TY  - BOOK
AU  - Few, Stephen
TI  - Information Dashboard Design: The Effective Visual Communication of Data
ET  - 1st
PB  - O'Reilly Media
CY  - Sebastopol, CA
PY  - 2006
ER  - """,
    # [4]
    """TY  - BOOK
AU  - Turban, Efraim
AU  - Sharda, Ramesh
AU  - Delen, Dursun
TI  - Decision Support and Business Intelligence Systems
ET  - 9th
PB  - Pearson Education
CY  - Boston, MA
PY  - 2011
ER  - """,
    # [5]
    """TY  - BOOK
AU  - Kasavana, Michael L.
AU  - Smith, Donald I.
TI  - Menu Engineering: A Practical Guide to Menu Analysis
ET  - 2nd
PB  - Hospitality Publications
CY  - Lansing, MI
PY  - 1990
ER  - """,
    # [6]
    """TY  - CONF
AU  - Agrawal, Rakesh
AU  - Srikant, Ramakrishnan
TI  - Fast algorithms for mining association rules
T2  - Proceedings of the 20th International Conference on Very Large Data Bases (VLDB'94)
SP  - 487
EP  - 499
CY  - Santiago, Chile
PY  - 1994
ER  - """,
    # [7]
    """TY  - BOOK
AU  - Kimball, Ralph
AU  - Ross, Margy
TI  - The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling
ET  - 3rd
PB  - John Wiley & Sons
CY  - Indianapolis, IN
PY  - 2013
ER  - """,
    # [8]
    """TY  - JOUR
AU  - Viano, Jason
AU  - Yolandha, Linda V.
AU  - Fernandez, Alvin A. R.
TI  - Menu engineering for restaurant performance analysis with Business Intelligence
JO  - Journal of Software Engineering and Information Systems
VL  - 1
IS  - 1
SP  - 13
EP  - 21
PY  - 2026
DO  - 10.35889/jseis.v1i1.23
ER  - """,
    # [9]
    """TY  - JOUR
AU  - Ivancsóné Horváth, Melinda
AU  - Bencsik, Valéria
AU  - Borbély, Ákos
TI  - Examining a menu on the basis of the Kasavana-Smith model in a Hungarian restaurant
JO  - Economica
VL  - 13
IS  - 4
SP  - 11
EP  - 24
PY  - 2022
DO  - 10.47282/economica/2022/13/4/12111
ER  - """,
    # [10]
    """TY  - JOUR
AU  - Purwati, Yuli
AU  - Karnila, Sari
TI  - Strategi peningkatan penjualan produk menu kopi menggunakan algoritma Apriori
JO  - Jurnal Informatika dan Rekayasa Perangkat Lunak (JATIKA)
VL  - 4
IS  - 1
SP  - 88
EP  - 97
PY  - 2023
DO  - 10.33365/jatika.v4i1.2489
ER  - """,
    # [11]
    """TY  - CONF
AU  - Marselina, Nia
AU  - Chandra, Yohan U.
AU  - Wardani, Dwi P.
AU  - Nugroho, Agung C.
TI  - Sales analysis using Apriori algorithm in coffee shops in Indonesia
T2  - Proceedings of the 8th International Conference on Information Technology and Digital Applications (ICITDA 2023)
SP  - 1
EP  - 6
CY  - Yogyakarta, Indonesia
PY  - 2023
DO  - 10.1109/ICITDA60772.2023.10373408
ER  - """,
    # [12]
    """TY  - JOUR
AU  - Ashari, Ahmad
AU  - Sukarsa, I Made
AU  - Rusjayanthi, Ni Kadek D.
TI  - Implementasi Market Basket Analysis dengan algoritma Apriori untuk rekomendasi bundling produk
JO  - Jurnal Ilmiah Merpati
VL  - 10
IS  - 2
SP  - 112
EP  - 123
PY  - 2022
DO  - 10.24843/JIM.2022.v10.i02.p05
ER  - """,
    # [13]
    """TY  - JOUR
AU  - Saputra, Benny
AU  - Tony, William
TI  - Rancang bangun dashboard penjualan pada gerai kopi berbasis web menggunakan Streamlit
JO  - Jurnal Sistem Komputer dan Informatika (JSON)
VL  - 5
IS  - 2
SP  - 245
EP  - 254
PY  - 2023
DO  - 10.30865/json.v5i2.7102
ER  - """,
    # [14]
    """TY  - JOUR
AU  - Malvin, Michael
TI  - Perancangan dashboard untuk visualisasi performa penjualan pada industri F&B menggunakan Python dan PostgreSQL
JO  - Jurnal Teknik Informatika dan Sistem Informasi (JUTISI)
VL  - 10
IS  - 1
SP  - 312
EP  - 324
PY  - 2024
DO  - 10.28932/jutisi.v10i1.7891
ER  - """,
    # [15]
    """TY  - BOOK
AU  - Pressman, Roger S.
AU  - Maxim, Bruce R.
TI  - Software Engineering: A Practitioner's Approach
ET  - 9th
PB  - McGraw-Hill Education
CY  - New York, NY
PY  - 2020
ER  - """,
    # [16]
    """TY  - JOUR
AU  - Maryani, Ika
AU  - Prasetio, Rio T.
AU  - Hidayat, Nurul
TI  - Comparison of the system development life cycle on prototyping and waterfall method on cafe Point of Sales information systems
JO  - Jurnal Mantik
VL  - 6
IS  - 2
SP  - 2012
EP  - 2020
PY  - 2022
ER  - """,
    # [17]
    """TY  - STAND
AU  - International Organization for Standardization
TI  - Information Processing: Documentation Symbols and Conventions for Data, Program and System Flowcharts, Program Network Charts and System Resources Charts
PB  - International Standard ISO 5807:1985
CY  - Geneva, Switzerland
PY  - 1985
ER  - """,
    # [18]
    """TY  - COMP
AU  - Python Software Foundation
TI  - Python 3.12 Documentation: The Python Standard Library
PY  - 2026
UR  - https://docs.python.org/3/
ER  - """,
    # [19]
    """TY  - COMP
AU  - The pandas Development Team
TI  - pandas: Powerful Python data analysis toolkit
PY  - 2026
UR  - https://pandas.pydata.org/pandas-docs/stable/
ER  - """,
    # [20]
    """TY  - COMP
AU  - The PostgreSQL Global Development Group
TI  - PostgreSQL 16.2 Documentation
PY  - 2026
UR  - https://www.postgresql.org/docs/16/
ER  - """,
    # [21]
    """TY  - COMP
AU  - Streamlit Inc.
TI  - Streamlit documentation: The fastest way to build and share data apps
PY  - 2026
UR  - https://docs.streamlit.io/
ER  - """,
    # [22]
    """TY  - COMP
AU  - Plotly Technologies Inc.
TI  - Plotly Open Source Graphing Library for Python
PY  - 2026
UR  - https://plotly.com/python/
ER  - """,
    # [23]
    """TY  - CONF
AU  - Kaur, Manpreet
AU  - Kang, Shivani
TI  - Market Basket Analysis: Identify the changing trends of market data using association rule mining
T2  - Proceedings of the 2016 International Conference on Computing for Sustainable Global Development (INDIACom)
SP  - 2356
EP  - 2361
CY  - New Delhi, India
PY  - 2016
ER  - """,
    # [24]
    """TY  - CONF
AU  - Brin, Sergey
AU  - Motwani, Rajeev
AU  - Ullman, Jeffrey D.
AU  - Tsur, Shalom
TI  - Dynamic itemset counting and implication rules for market basket data
T2  - Proceedings of the 1997 ACM SIGMOD International Conference on Management of Data (SIGMOD'97)
SP  - 255
EP  - 264
CY  - Tucson, AZ
PY  - 1997
DO  - 10.1145/253260.253325
ER  - """,
    # [25]
    """TY  - BOOK
AU  - McKinney, Wes
TI  - Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter
ET  - 3rd
PB  - O'Reilly Media
CY  - Sebastopol, CA
PY  - 2022
ER  - """,
    # [26]
    """TY  - BOOK
AU  - Connolly, Thomas M.
AU  - Begg, Carolyn E.
TI  - Database Systems: A Practical Approach to Design, Implementation, and Management
ET  - 6th
PB  - Pearson Education
CY  - Boston, MA
PY  - 2015
ER  - """
]

ris_content = "\n\n".join(ris_entries) + "\n"
with open("mendeley_library.ris", "w", encoding="utf-8") as f:
    f.write(ris_content)

shutil.copyfile("mendeley_library.ris", r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\mendeley_library.ris")
print("mendeley_library.ris successfully updated and synced!")
