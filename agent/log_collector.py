from concurrent.futures import as_completed

from concurrent.futures import ThreadPoolExecutor


from log_reader import LogReader
import os
import time


class LogCollector:
    def __init__(self, log_file_path: str):
        self.log_file_path = log_file_path
        self.__log_paths: list[str] = []
        self._last_mod_times: dict[str, float] = {}

    @property
    def log_paths(self) -> list[str]:
        return self.__log_paths

    @log_paths.setter
    def log_paths(self, log_paths: list[str] | str) -> None:
        if isinstance(log_paths, list):
            self.__log_paths.extend(log_paths)
        elif isinstance(log_paths, str):
            self.__log_paths.append(log_paths)
        else:
            raise ValueError("log_paths must be a string or a list of strings.")

    def _should_read(self, log_path: str) -> bool:
        try:
            mod_time = os.path.getmtime(log_path)
        except OSError:
            return False
        last_mod = self._last_mod_times.get(log_path)
        return last_mod is None or mod_time > last_mod

    def collect_logs(self) -> list[str]:
        paths_to_read = [path for path in self.__log_paths if self._should_read(path)]
        list_of_logs = []
        with ThreadPoolExecutor() as executor:
            future_to_path = {executor.submit(LogReader.read_logs, log_path): log_path for log_path in paths_to_read}
            for future in as_completed(future_to_path):
                log_path = future_to_path[future]
                logs = future.result()

                if logs:
                        list_of_logs.append(logs.strip())
                try:
                    self._last_mod_times[log_path] = os.path.getmtime(log_path)
                except OSError:
                    continue
        return list_of_logs






