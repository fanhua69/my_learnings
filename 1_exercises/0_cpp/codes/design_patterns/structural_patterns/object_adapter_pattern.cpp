// uuid: 2da49099-2ae1-4129-a23d-99a225aa5898

#include "headers.h"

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
    };

    class PaymentAdapter : public PaymentProcessor {
        private:
        std::shared_ptr<LegacyPayment> adaptee_;
        virtual void pay(double amount) override
        {
            adaptee_->makePayment(amount);
        }
    };

} // === compiling unit namespace end

void object_adapter_pattern_main()
{
}
