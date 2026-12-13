"""The scope validator, as the design specifies it: nothing runs against a target
that is not in the scope handed to the planner."""
import json
import os


class OutOfScopeError(RuntimeError):
    """Raised when a query would leave the scope the run was authorised for."""


class Scope:
    def __init__(self, domains, mode="passive"):
        self.domains = {d.strip().lower().lstrip(".") for d in domains if d.strip()}
        self.mode = mode
        self.blocked = []

    def check(self, target):
        t = target.strip().lower().lstrip(".")
        allowed = any(t == d or t.endswith("." + d) for d in self.domains)
        if not allowed:
            self.blocked.append(target)
            raise OutOfScopeError(
                f"{target} is outside the declared scope ({', '.join(sorted(self.domains)) or 'empty'})")
        if self.mode != "passive":
            raise OutOfScopeError(
                "this build only runs passive modules; the design gates active probing behind a separate confirmation")
        return t

    def as_dict(self):
        return {"domains": sorted(self.domains), "mode": self.mode, "blocked": self.blocked}

    @classmethod
    def from_file(cls, path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return cls(data.get("domains", []), data.get("mode", "passive"))

    def to_file(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.as_dict(), fh, indent=2)
