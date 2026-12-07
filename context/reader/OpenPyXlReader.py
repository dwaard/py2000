from openpyxl import load_workbook

class OpenPyXlReader:

    def __init__(self, filename, start_row=1, first_col=1, last_col=4):
        print ("Reading %s with OpenPyXl..." % filename)
        self.current_row = start_row
        self.first_col = first_col
        self.last_col = last_col
        workbook = load_workbook(filename, data_only=True)
        self.current_row = start_row
        self.worksheet = workbook.active

    def __iter__(self):
        return self

    def __next__(self):
        if self.current_row < 0 or self.current_row > self.worksheet.max_row:
            raise StopIteration
        else:
            result = [self.worksheet.cell(self.current_row, col).value for col in range(self.first_col, self.last_col + 1)]
            self.current_row += 1
            return result
