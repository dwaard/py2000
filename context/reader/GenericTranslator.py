from openpyxl import load_workbook

class GenericTranslator:

    def __init__(self, reader, edition, start_row=1, title_col=1, artist_col=2, year_col=3, position_col=0):
        self.reader = reader
        self.edition = edition
        self.title_col = title_col
        self.artist_col = artist_col
        self.year_col = year_col
        self.position_col = position_col

    def __iter__(self):
        return self

    def __next__(self):
        row = self.reader.__next__()
        return [
            row[self.title_col],
            row[self.artist_col],
            int(row[self.year_col]),
            self.edition,
            int(row[self.position_col]), 
        ]
