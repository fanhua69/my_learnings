
from model.user_api import UserApi
from viewmodel.user_viewmodel import UserViewModel
from view.cli_view import CliView

CliView(UserViewModel(UserApi())).run()
