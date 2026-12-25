class CliView:  # View: only display/input, binds to ViewModel
    def __init__(self,vm): self.vm=vm
    def show(self):
        print(f"[{self.vm.instance}]")
        for u in self.vm.users: print(u["id"],u["name"],u["email"])
    def run(self):
        while True:
            cmd=input("list/add/delete/quit: ").strip()
            if cmd=="quit": break
            if cmd=="list": self.vm.refresh(); self.show()
            elif cmd=="add":
                self.vm.add(input("name: "),input("email: ")); self.show()
            elif cmd=="delete":
                self.vm.remove(int(input("id: "))); self.show()
