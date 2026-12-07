import csv

class CSVReader:

    def __init__(self, filename, delimiter=';', encoding='latin1'):
        print ("Reading %s..." % filename)
        self.reader = csv.reader(open(filename, 'r', encoding=encoding),
                               delimiter=delimiter, quotechar='|', quoting=csv.QUOTE_MINIMAL)
        self.first = True

    def __iter__(self):
        return self

    def __next__(self):
        return self.reader.__next__()
