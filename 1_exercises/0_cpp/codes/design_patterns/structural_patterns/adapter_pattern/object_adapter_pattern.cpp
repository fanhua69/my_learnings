// uuid: 2da49099-2ae1-4129-a23d-99a225aa5898

#include "headers.h"

#include <cassert> //

namespace // === compiling unit namespace start
{

    class PaymentProcessor {
        public:
        virtual void pay(double amount) = 0;
        virtual ~PaymentProcessor() = default;
    };

    class LegacyPayment
    {
        public:
        void makePayment(double amount) {
            cout << "Legacy payment " << amount << endl;
        }
        int data =1234;
    };

    class PaymentAdapter : public PaymentProcessor {
        private:
        std::shared_ptr<LegacyPayment> adaptee_;

        public:
        explicit PaymentAdapter(std::shared_ptr<LegacyPayment> adaptee)
        : adaptee_(std::move(adaptee)) {}

        virtual void pay(double amount) override
        {
            adaptee_->makePayment(amount);
        }
    };

} // === compiling unit namespace end

void object_adapter_pattern_main()
{
    auto legacy = std::make_shared<LegacyPayment> ();

    PaymentAdapter p(legacy) ;
    assert(legacy != nullptr);
    assert(legacy.use_count() ==2);

    cout << legacy.use_count() << "\n";
    cout << legacy << endl;
    cout << legacy->data << '\n';
    cout << legacy.get() << '\n';
    cout << &legacy << '\n';
    cout << sizeof(void*) << endl;
    cout << "0x" << uppercase << hex << setfill('0') << setw(16)
     << reinterpret_cast<uintptr_t>(legacy.get()) << '\n';

    p.pay(10);
}
