from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

# Create your models here.

class TaggedItemManager(models.Manager):
  def get_tags_for(self, obj_type, obj_id):
    content_type = ContentType.objects.get_for_model(obj_type)
    
    return tagItem.objects \
      .select_related('tag') \
        .filter(
          content_type = content_type,
          object_id = obj_id
        )

class tag(models.Model):
  
  title = models.CharField(max_length=255)
  
  def __str__(self) -> str:
    return self.title
  
class tagItem(models.Model):
  # include that manager that connect tagItem with product or object type.
  objects = TaggedItemManager()
  
  tag = models.ForeignKey(tag, on_delete=models.CASCADE)
  
  content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
  object_id = models.PositiveBigIntegerField()
  
  content_object = GenericForeignKey()