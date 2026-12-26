// uuid: f40078c4-5b88-4efb-ad87-d1edfe3874f8

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Database {
        public:
        Database() {
            cout << "Database created \n";
        }
        ~Database() {
            cout << "Database Destroyed \n";
        }

        void query() const {
            cout << "Database query \n";
        }
    };

} // === compiling unit namespace end

void owership_transfer_of_unique_pointer_main()
{
    auto p1 = std::make_unique<Database> ();
    cout << "p1 : "
        << static_cast<bool>(p1) << "\n";

    auto p2 = std::move(p1);
    cout << "After Move: \n " ;

    cout << "p1: " << static_cast<bool>(p1) << "\n";
    cout << "p2: " << static_cast<bool>(p2) << '\n';
    p2->query();
}
