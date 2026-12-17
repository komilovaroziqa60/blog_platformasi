const API_URL = "/api/posts/";

function cardParts(post) {
  const text = post.body.length > 120 ? `${post.body.slice(0, 120)}...` : post.body;
  return [post.title, text, `${post.category_name}, yoqtirishlar: ${post.likes_count}, izohlar: ${post.comments_count}`];
}

