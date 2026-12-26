from django import forms
from .catalog import heroes


class HeroForm(forms.Form):
    player_hero = forms.ChoiceField(
        label="Your hero",
    )
    enemy_heroes = forms.MultipleChoiceField(
        widget=forms.CheckboxSelectMultiple, label="Opposing heroes",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [(hero["name"], hero["name"]) for hero in heroes()]
        self.fields["player_hero"].choices = [("", "Choose your hero")] + choices
        self.fields["enemy_heroes"].choices = choices


class HeroStatsForm(forms.Form):
    hero = forms.ChoiceField(label="Hero")
    level = forms.TypedChoiceField(
        choices=[(n, n) for n in range(1, 15)], coerce=int, label="Level"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["hero"].choices = [(hero["id"], hero["name"]) for hero in heroes()]
