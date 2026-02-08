from django.shortcuts import redirect

def login_required_session(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('login_user_id'):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper
