import json
from pathlib import Path
from dataclasses import dataclass

@dataclass
class BudgetData:
    prices: dict[str, float]
    percentages: dict[str, int]
    
    def default():
        return dict(
            prices={
                "balance": 0.0,
                "wants": 0.0,
                "needs": 0.0,
                "savings": 0.0,
                "roth": 0.0,
                "investments": 0.0
            },
            percentages={
                "wants": 0,
                "needs": 0,
                "savings": 0,
                "roth": 0,
                "investments": 0,
            }
        )

class FileManager:
    def __init__(self, data_dir: str = "."):
        self.data_dir = Path(data_dir)
        self.data_file = self.data_dir / "data.json"
        self.presets_file = self.data_dir / "presets.json"
        
    def load_json(self, file_path: Path, default_data: dict) -> dict:
        try:
            if not file_path.exists():
                print(f"Creating {file_path} with default values")
                self.save(file_path, default_data)
                return default_data
                
            with open(file_path, 'r') as f:
                return json.load(f)
                
        except json.JSONDecodeError:
            self.save(file_path, default_data)
            return default_data
        except Exception:
            raise
    
    def save(self, file_path: Path, data: dict) -> None:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)


class BudgetCalculator:
    
    @staticmethod
    def calculate_allocations(balance: float, percentages: dict[str, float]):
        return {
            category: round((balance * percentage) / 100, 2)
            for category, percentage in percentages.items()
        }
    
    @staticmethod
    def validate_percentages(percentages: dict[str, int]):
        return sum(percentages.values()) == 100
    
    @staticmethod
    def calculate_total_allocation(prices: dict[str, float], exclude_balance: bool = True):
        if exclude_balance:
            return sum(amount for category, amount in prices.items() if category != "balance")
        return sum(prices.values())


class BudgetManager:
    def __init__(self, data_dir: str = "."):
        self.file_manager = FileManager(data_dir)
        self.calculator = BudgetCalculator()
        self.load()
    
    def load(self):
        default_budget = BudgetData.default()
        data = self.file_manager.load_json(self.file_manager.data_file, default_budget)
        self.budget_data = BudgetData(**data)

        default_presets = {"default": self.budget_data.percentages.copy()}
        self.presets = self.file_manager.load_json(self.file_manager.presets_file, default_presets)

    def save_data(self):
        self.file_manager.save(self.file_manager.data_file, dict(self.budget_data.__dict__))
    
    def save_presets(self) -> None:
        self.file_manager.save(self.file_manager.presets_file, self.presets)
    
    # Balance Management
    def set_balance(self, amount: float) -> str:
        if amount < 0:
            return ("Balance cannot be negative")
        
        self.budget_data.prices["balance"] = round(amount, 2)
        self._recalculate_allocations()
        self.save_data()
        return f"Balance set to ${amount:.2f}"
    
    def update_category_amount(self, category: str, amount: float) -> str:
        if category not in self.budget_data.prices:
            raise ValueError(f"Category '{category}' does not exist")
        
        if amount < 0:
            raise ValueError("Amount cannot be negative")
        
        self.budget_data.prices[category] = round(amount, 2)
        self._update_balance_from_allocations()
        self.save_data()
        return f"{category.capitalize()} updated to ${amount:.2f}"
    
    def _recalculate_allocations(self) -> None:
        balance = self.budget_data.prices["balance"]
        allocations = self.calculator.calculate_allocations(balance, self.budget_data.percentages)
        
        for category, amount in allocations.items():
            self.budget_data.prices[category] = amount
    
    def _update_balance_from_allocations(self) -> None:
        total = self.calculator.calculate_total_allocation(self.budget_data.prices)
        self.budget_data.prices["balance"] = round(total, 2)
    
    def set_percentages(self, percentages: dict[str, int]) -> str:
        if not self.calculator.validate_percentages(percentages):
            raise ValueError("Percentages must sum to 100")
        
        for category in percentages:
            if category not in self.budget_data.prices:
                self.budget_data.prices[category] = 0.0
        
        categories_to_remove = [
            cat for cat in self.budget_data.prices 
            if cat != "balance" and cat not in percentages
        ]
        for category in categories_to_remove:
            del self.budget_data.prices[category]
        
        self.budget_data.percentages = percentages.copy()
        self._recalculate_allocations()
        self.save_data()
        return "Percentages updated successfully"
    
    def create_preset(self, name: str, percentages: dict[str, int]) -> str:
        name = name.lower().strip()
        if not name:
            raise ValueError("Preset name cannot be empty")
        
        
        if not self.calculator.validate_percentages(percentages):
            raise ValueError("Percentages must sum to 100")
        
        self.presets[name] = percentages
        self.save_presets()
        return f"Preset '{name}' created successfully"
    
    def apply_preset(self, name: str) -> str:
        name = name.lower().strip()
        if name not in self.presets:
            raise ValueError(f"Preset '{name}' not found")
        
        return self.set_percentages(self.presets[name])
    
    def delete_preset(self, name: str) -> str:
        name = name.lower().strip()
        if name not in self.presets:
            raise ValueError(f"Preset '{name}' not found")
        
        if name == "default":
            raise ValueError("Cannot delete default preset")
        
        del self.presets[name]
        self.save_presets()
        return f"Preset '{name}' deleted successfully"
    
    def get_preset_names(self) -> list[str]:
        return list(self.presets.keys())
    
    
    def add_category(self, name: str, percentage: int = 0) -> str:
        name = name.lower().strip()
        if not name:
            raise ValueError("Category name cannot be empty")
        
        if name in self.budget_data.prices:
            raise ValueError(f"Category '{name}' already exists")
        
        self.budget_data.prices[name] = 0.0
        self.budget_data.percentages[name] = percentage
        self.save_data()
        return f"Category '{name}' added successfully"
    
    def remove_category(self, name: str) -> str:
        name = name.lower().strip()
        if name not in self.budget_data.prices:
            raise ValueError(f"Category '{name}' not found")
        
        if name == "balance":
            raise ValueError("Cannot remove balance category")
        
        del self.budget_data.prices[name]
        if name in self.budget_data.percentages:
            del self.budget_data.percentages[name]
        
        self.save_data()
        return f"Category '{name}' removed successfully"
    
    def get_budget_summary(self) -> str:
        lines = ["=== BUDGET SUMMARY ==="]
        for category, amount in self.budget_data.prices.items():
            percentage = self.budget_data.percentages.get(category, 0)
            if category == "balance":
                lines.append(f"{category.capitalize()}: ${amount:.2f}")
            else:
                lines.append(f"{category.capitalize()}: ${amount:.2f} ({percentage}%)")
        return "\n".join(lines)
    
    def get_preset_summary(self, name: str) -> str:
        if name not in self.presets:
            raise ValueError(f"Preset '{name}' not found")
        
        lines = [f"=== PRESET: {name.upper()} ==="]
        for category, percentage in self.presets[name].items():
            lines.append(f"{category.capitalize()}: {percentage}%")
        return "\n".join(lines)
    
    def get_categories(self) -> list[str]:
        return [cat for cat in self.budget_data.prices.keys() if cat != "balance"]
    
    def validate_data_integrity(self) -> list[str]:
        issues = []
        
        if not self.calculator.validate_percentages(self.budget_data.percentages):
            issues.append("Percentages do not sum to 100")
        
        price_cats = set(self.budget_data.prices.keys()) - {"balance"}
        percent_cats = set(self.budget_data.percentages.keys())
        
        missing_percentages = price_cats - percent_cats
        missing_prices = percent_cats - price_cats
        
        if missing_percentages:
            issues.append(f"Categories missing percentages: {missing_percentages}")
        if missing_prices:
            issues.append(f"Categories missing prices: {missing_prices}")

        return issues
