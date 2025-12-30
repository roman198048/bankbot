"""Jinja2 templates."""
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

template_dir = Path(__file__).parent / "templates"
env = Environment(
    loader=FileSystemLoader(str(template_dir)),
    autoescape=True
)

templates = env

