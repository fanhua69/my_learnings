// uuid: f881acf3-9a17-45b8-851d-219b0224754b

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Database : public std::enable_shared_from_this<Database>
    {
        public:
        std::shared_ptr<Database> getShared(){
            return shared_from_this ();
        }

        std::weak_ptr<Database> getWeak() {
            return weak_from_this();
        }

        void connect () {
            std::cout << "Database connected \n";
        }
    };

} // === compiling unit namespace end

void enable_shared_from_this_main()
{
    auto p1 = std::make_shared<Database> ();
    auto p2 = p1->getShared();
    cout << p1.use_count() << '\n';
    cout << p2.use_count() << '\n';
    auto p3 = p1->getWeak();
    cout << p3.use_count() << endl;
}
