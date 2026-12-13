"""The passive sub-agents. Each one takes a target, returns a typed dict, and owns
exactly one source, as 06-solution.md describes. They are plain functions so they can
run concurrently without sharing state."""
