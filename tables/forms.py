from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Book
from datetime import date
from dal import autocomplete


class CategoryCheckboxes(forms.CheckboxSelectMultiple):

    def create_option(self, name, value, label, selected, index, **kwargs):
        option = super().create_option(
            name, value, label, selected, index, **kwargs
        )
        option['attrs']['class'] = 'form-check-input'
        return option


class BookForm(forms.ModelForm):

    class Meta:
        model = Book
        fields = [
            'author',
            'title',
            'publisher',
            'place',
            'year',
            'category',
        ]

        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': _('Enter the book title...')
                },
            ),

            'author': autocomplete.ModelSelect2Multiple(
                url='books:author-autocomplete',
                attrs={
                    'class': 'form-select',
                    'data-placeholder': _('Write names of book authors...')
                },
            ),
            'place': autocomplete.ModelSelect2(
                url='books:place-autocomplete',
                attrs={
                    'class': 'form-select',
                    'data-placeholder': _('Write the place of book publication...')
                },
            ),
            'publisher': autocomplete.ModelSelect2(
                url='books:publisher-autocomplete',
                attrs={
                    'class': 'form-select',
                    'data-placeholder': _('Write a name of the book publisher...')
                },
            ),
            'year': autocomplete.ModelSelect2(
                url='books:year-autocomplete',
                attrs={
                    'class': 'form-select',
                    'data-placeholder': _('Write the publication year ...')
                },
            ),
            'category': CategoryCheckboxes(),
        }

        labels = {
            'author': _('Author'),
            'title': _('Title'),
            'publisher': _('Publisher'),
            'place': _('Place'),
            'year': _('Year'),
            'category': _('Category')
        }

    def clean_year(self):
        year = self.cleaned_data.get("year")
        if year:
            year_value = year.name
            if year_value > date.today().year or year_value < 0:
                raise forms.ValidationError(_("Not a valid year"))
        return year
