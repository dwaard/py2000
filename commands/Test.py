import os, yaml, csv
from datetime import datetime
import commands
from itertools import islice
from context import reader
import questionary
import pandas as pd
from context.EditionProcessor import EditionProcessor
from colorama import Fore, Back, Style

class Test(commands.AbstractCommand):
    
    def print_help(self, context):
        print("Tries to read the given edition")


    def execute(self, context):
        if len(self.args) > 0:
            # The optional user argument is assumed to be the edition
            self.try_read(context, int(self.args[0]))
        else:
            edition_to_import_to = context.current_edition + 1
            while reader.has_config_for(edition_to_import_to):
                self.try_read(context, edition_to_import_to)
                edition_to_import_to += 1
        return False


    def try_read(self, context, edition):
        print(f"Testing edition {edition}")

        if (reader.has_config_for(edition)):
            config = reader.get_config(edition)
        else:
            print(f"No config found for edition {edition}, skipping.")
            answer = questionary.confirm("Do you want to create it?").ask()
            if answer == False:
                return
            config = self.build_config(edition)

        if not config:
            print("No config created, skipping edition.")
            return        
        print(f"Test reading edition {edition}.")
        # TODO Instantiate an EditionProcessor and use it to extract sample data for user for the next steps
        testreader = reader.get_reader_for(config["filename"], edition, **config["fileconfig"])
        processor = EditionProcessor(edition_reader=testreader, 
                                    existing_data=context.data,
                                    min_certain_ratio=config["min_certain_ratio"],
                                    min_relevant_ratio=config["min_relevant_ratio"])

        processor.process_new_songs()
        processor.process_exact_matches()
        processor.process_manual_matches(config["manual_matches"])
        processor.process_near_matches()
        processor.process_rest_as_new()
        processor.print_status()
        if processor.has_problems():
            print(f"{Fore.RED}Problems found in edition {edition}{Style.RESET_ALL}")
            processor.print_problems()
        else:
            print(f"{Fore.GREEN}No problems found in edition {edition}{Style.RESET_ALL}")

        # TODO Let the user set the min_certain_ratio by showing the top of the problems list and 
        #      select the first non-match from the top

        # TODO Let the user set the temporary min_relevant_ratio by showing the top of the near-matches list and
        #      select the last real match from the top

        # TODO Let the user select the manual matches by checking them from the remaining problems and near-matches
        config["manual_matches"] = []
        
        if True:
            return
        # TODO test and confirm the config with the user

        # Save the config
        reader.create_config(
            edition,
            config
        )
        print(f"Config for edition {edition} created.")

        for row in islice( reader.get_reader_for(config["filename"], edition, **config["fileconfig"]), 10):
            print(f"{row[4]}: Artist: {row[1]}; Title: {row[0]}; Year: {row[2]}; ")


    def build_config(self, edition):
        config = {}
        print(f"Building config for edition {edition}")
        config["filename"] = self.get_filename_from_user()
        if not config["filename"]:
            return False
        config["fileconfig"] = self.get_fileconfig_from_user(config["filename"], edition)
        if not config["fileconfig"]:
            return False
        # Save the config
        reader.create_config(
            edition,
            config
        )
        return config


    def get_filename_from_user(self):
        # Let the user select a file from the raw folder
        unassigned_files = reader.list_unassigned_raw_files()
        if len(unassigned_files) == 0:
            print("No unassigned raw files found.")
            return False
        filename = questionary.select(
            "Select a file from the raw folder:",
            choices=unassigned_files
        ).ask()
        if not filename:
            return False
        return filename


    def get_fileconfig_from_user(self, filename, edition):
        fileconfig = {}
        filepath = os.path.join(os.environ["RAW_FOLDER"], filename)
        edition_reader=reader.get_raw_reader_for(filename)
        # Read the first 10 rows and let the user select the start row
        sample_rows = [f"{i+1}: {row}" for i, row in enumerate(list(islice(edition_reader, 10)))]
        # start_row = questionary.text("Enter start row (default 1):", default="1").ask()
        start_row = questionary.select(
            "Select start row:",
            choices=sample_rows
        ).ask()
        print(f"Selected start row: {start_row}")
        if not start_row:
            return False
        fileconfig['start_row'] = int(start_row.split(":")[0]) - 1  # Convert to 0-based index
        # Configure column mappings
        edition_reader=reader.get_raw_reader_for(filename, start_row=fileconfig['start_row'])
        sample_rows = [row for i, row in enumerate(list(islice(edition_reader, 3)))]
        print("Sample rows:")
        df = pd.DataFrame(sample_rows, columns=range(len(sample_rows[0])))
        print(df)
        # title_col=2, artist_col=3, year_col=4, position_col=1
        base_config = {
            'title_column': ['title_col', 1],
            'artist_column': ['artist_col', 2],
            'year_column': ['year_col', 3],
            'position_column': ['position_col', 0],
        }
        column_settings = {}
        for field in base_config.keys():
            col_config = base_config[field]
            # TODO repeat prompt until valid input. Valid input is:
            # - a number, within range of columns in sample_rows
            # - not previously assigned to another field
            column_choice = questionary.text(
                f"Enter column number for {field.replace('_', ' ')}:",
                default=str(col_config[1])
            ).ask()
            if not column_choice:
                return False
            # TODO validate that the input is a number and within range
            # else repeat prompt 
            value = int(column_choice)
            if value != col_config[1]:
                column_settings[field] = value
        # TODO Confirm column configuraion with user
        # Set the column settings in fileconfig
        for key, value in column_settings.items():
            fileconfig[key] = value
        return fileconfig