from django.http import Http404
from django.shortcuts import get_object_or_404, render 
from django.http import HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.mail import send_mail
from .import forms
from django.db.models import Count



# Create your views here.
from .models import Post
from .forms import EmailPostForm, CommentForm
from django.views.decorators.http import require_POST
from taggit.models import Tag

def post_list(request,tag_slug=None):
    posts=Post.objects.all()
    tag=None
    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        posts = posts.filter(tags__in=[tag])
    post_list = Post.objects.all()
    paginator=Paginator(post_list,3)
    page_number=request.GET.get('page',1)
    posts=paginator.get_page(page_number)
    
    try:
        posts=paginator.page(page_number)
    except EmptyPage:
        posts=paginator.page(paginator.num_pages)
    except PageNotAnInteger:
        posts=paginator.page(1)

    return render(request,'blog/list.html',{'posts':posts,'tag':tag})


from django.shortcuts import get_object_or_404, render
from .models import Post

def post_detail(request, year, month, day, slug, id):
    post = get_object_or_404(Post,
                             id=id,
                             slug=slug,
                             publish__year=year,
                             publish__month=month,
                             publish__day=day)
 
    comment=post.comments.filter(active=True)
    form=CommentForm()

    post_tags_ids = post.tags.values_list('id', flat=True)
    similar_posts = Post.published.filter(
        tags__in=post_tags_ids
    ).exclude(id=post.id)
    similar_posts = similar_posts.annotate(
        same_tags=Count('tags')
    ).order_by('-same_tags', '-publish')[:4]

    # try:
    #     post=Post.objects.get(id=id)
    # except Post.DoesNotExist:
    #     raise (Http404('Post does not exist'))
    return render(request, 'blog/detail.html', {'post': post, 'comments': comment, 'form': form,'similar_posts':similar_posts})





def home(request):
    return HttpResponse("Hello, Django!")

def post_share(request, post_id):
    post = get_object_or_404(Post, id=post_id, status=Post.Status.PUBLISHED)
    sent = False

    if request.method == 'POST':
        form = EmailPostForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            post_url = request.build_absolute_uri(post.get_absolute_url())
            subject =(f"{cd['name']} recommends you read {post.title}")
            message = f"Read {post.title} at {post_url}\n\n{cd['name']}\'s comments: {cd['comments']}"
            send_mail(subject=subject, message=message, from_email=None, recipient_list=[cd['to']])

        else:
            form = EmailPostForm()
        return render(request, 'blog/post/share.html', {'post': post, 'form': form, 'sent': sent})
@require_POST
def post_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id, status=Post.Status.PUBLISHED)
    comment = None
    form = CommentForm(data=request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
    return render(request, 'blog/post/comment.html', {'post': post, 'form': form, 'comment': comment})



    
   

        

 