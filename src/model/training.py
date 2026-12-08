from __future__ import annotations
from dataclasses import dataclass, field

from src.model.dashboard import Cell

from libRunning import SectionModel, TrainingModel

@dataclass
class Training:
    date: str
    note: str = ""
    sections: dict[str, Cell] = field(default_factory=dict)
    aggregations: dict[str, Cell] = field(default_factory=dict)
    paths: list[str] = field(default_factory=list)

    def add_path_section(self, path: str, name: str, model: SectionModel) -> None:
        if path not in self.paths:
            self.paths.append(path)

        self.sections[f"{path}/{name}"] = Cell.create_instance(model)

    def add_path_aggregation(self, path: str, name: str, model: SectionModel) -> None:
        if path not in self.paths:
            self.paths.append(path)

        self.aggregations[f"{path}/{name}"] = Cell.create_instance(model)

    def _get_path_items(self, path: str, items: dict[str, Cell]) -> dict[str, Cell]:
        output: dict[str, Cell] = {}
        for key, value in items.items():
            parts = key.split("/")
            if parts[0] == path:
                output[parts[1]] = value
        return output

    def get_path_sections(self, path: str) -> dict[str, Cell]:
        return self._get_path_items(path, self.sections)

    def get_path_aggregations(self, path: str) -> dict[str, Cell]:
        return self._get_path_items(path, self.aggregations)

    @staticmethod
    def convert(model: TrainingModel) -> Training:
        note = model.note if model.note else ""
        training = Training(date=model.date, note=note)
        for path, sections in model.sections.items():
            for section in sections:
                training.add_path_section(path, section.name, section)
        for path, aggregations in model.aggregations.items():
            for agg in aggregations:
                training.add_path_aggregation(path, agg.name, agg)
        return training
