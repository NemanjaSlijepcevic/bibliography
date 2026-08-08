from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

from .search import fold, sort_key


class SearchKeyMixin(models.Model):
    """Keeps a normalised copy of the model's own display text.

    SQLite folds case for ASCII only, so a Cyrillic query was case-sensitive,
    and a Latin query could never match a Cyrillic record. Searching a folded
    copy instead of the original sidesteps both. See tables/search.py.

    The field is derived, never entered: it is rewritten on every save, so it
    cannot drift from the value it mirrors.
    """

    search_key = models.CharField(max_length=200, blank=True, default="", editable=False)
    sort_key = models.CharField(max_length=200, blank=True, default="", editable=False,
                                db_index=True)

    #: attribute this model normalises
    SEARCH_SOURCE = "name"

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        source = getattr(self, self.SEARCH_SOURCE, "")
        self.search_key = fold(source)
        self.sort_key = sort_key(source)
        super().save(*args, **kwargs)


class Author(SearchKeyMixin):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ('sort_key',)

    def __str__(self):
        return self.name


class Publisher(SearchKeyMixin):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ('sort_key',)

    def __str__(self):
        return self.name


class Place(SearchKeyMixin):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ('sort_key',)

    def __str__(self):
        return self.name


class Year(models.Model):
    name = models.IntegerField(unique=True)

    class Meta:
        ordering = ('name',)

    def __str__(self):
        return str(self.name)


class Category(SearchKeyMixin):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ('sort_key',)

    def __str__(self):
        return self.name


class Book(SearchKeyMixin):
    SEARCH_SOURCE = "title"

    author = models.ManyToManyField(Author, blank=False, db_index=True)
    title = models.CharField(max_length=80)
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True, blank=True, db_index=True)
    place = models.ForeignKey(Place, on_delete=models.SET_NULL, null=True, blank=True, db_index=True)
    year = models.ForeignKey(Year, on_delete=models.SET_NULL, null=True, blank=True, db_index=True)
    category = models.ManyToManyField(Category, blank=True, db_index=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_DEFAULT, default=1, related_name='book_created')
    created_at = models.DateTimeField(auto_now_add=True)
    edited_by = models.ForeignKey(User, on_delete=models.SET_NULL, default=1, blank=True, null=True, related_name='book_edited')   # noqa: E501

    class Meta:
        ordering = ('author__sort_key', 'sort_key')

    def __str__(self):
        author_names = ', '.join([author.name for author in self.author.all()][:3])
        if self.author.count() > 3:
            author_names += '...'
        return f"{author_names}: {self.title}"

    def get_absolute_url(self):
        return reverse("books:book-update", kwargs={"pk": self.id})
