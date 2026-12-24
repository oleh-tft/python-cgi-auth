from controllers.base.controller_base import ControllerBase

class ControllerMvc(ControllerBase) :

    def service(self):
        path_action = self.request.path_action
        controller_action = path_action.lower() if path_action != None else 'index'
        controller_method = getattr(self, controller_action, None)
        if controller_method == None:
            self.send404(f"{self.__class__.__name__} has no action '{controller_action}'")
        else:
            controller_method()