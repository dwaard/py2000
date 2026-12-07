import xlrd

class XlrdReader:

    def __init__(self, filename, start_row=0, first_col=1, last_col=4, encoding='cp1252'):
        print ("Reading %s with Xlrd..." % filename)
        self.current_row = start_row
        self.first_col = first_col
        self.last_col = last_col
        workbook = xlrd.open_workbook(filename, encoding_override=encoding)
        self.worksheet = workbook.sheet_by_index(0)
        print(f"Worksheet has {self.worksheet.nrows} rows and {self.worksheet.ncols} columns.")

    def __iter__(self):
        return self

    def __next__(self):
        if self.current_row >=self.worksheet.nrows:
            raise StopIteration
        else:
            result = [self.worksheet.cell(self.current_row, col).value for col in range(0, self.worksheet.ncols)]
            self.current_row += 1
            return result
