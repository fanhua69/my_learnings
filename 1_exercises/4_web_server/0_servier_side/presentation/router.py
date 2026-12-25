
from presentation.user_controller import UserController

class Router:  # Router: path -> controller
    def __init__(self,service,instance): 
        self.controller=UserController(service,instance)

    def dispatch(self,method,path,body): 
        return self.controller.handle(method,path,body)
