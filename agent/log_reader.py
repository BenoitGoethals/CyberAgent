import logging


class LogReader:

    @staticmethod
    def read_logs(file_path):
        try:
            with open(file_path, 'r') as file:
                lines = file.readlines()
            if lines:
                return lines[-1].rstrip('\n')
            else:
                return None  # or "", depending on your needs
        except FileNotFoundError:
            logging.error(f"The file {file_path} does not exist.")
            return None
        except Exception as e:
            logging.error(f"An error occurred while reading the file {file_path}: {e}")
            return None
