// uuid: 83031b3b-0ee8-41a2-8a19-68b9504e3792

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Device {
        public:
        virtual void turnOn() = 0;
        virtual void turnOff() = 0;
        virtual void setVolume(int volume) =0;
        virtual ~Device() = default;
    };

    class TV : public Device
    {
        void turnOn() override {
            cout << "TV is on \n";
        }

        void turnOff() override {
            cout << "TV is off \n";
        }

        void setVolume(int volume) override {
            cout << "TV volume is set to: " << volume << '\n';
        }
    };

    class Radio : public Device {
        public:
        void turnOn() override {
            std::cout << "Radio is turned on \n";
        }

        void turnOff() override {
            std::cout << "Radio is turned off\n";
        }
        void setVolume(int volume) override {
            std::cout << "Radio volume " << volume << '\n';
        }
    };

    class RemoteControl {
        protected:
        std::shared_ptr<Device> device;
        public:
        explicit RemoteControl (std::shared_ptr<Device> d) : device (std::move(d)) {}
        virtual void powerOn() {
            device ->turnOn();
        }

        virtual void powerOff() {
            device ->turnOff();
        }

        virtual ~RemoteControl () = default;
    };

    class AdvancedRemoteControl : public RemoteControl {
        public:
        using RemoteControl::RemoteControl;

        void mute () {
            device ->setVolume(0);
        }

        void setVolume(int volume)
        {
            device ->setVolume(volume);
        }
    };

} // === compiling unit namespace end

void bridge_pattern_main()
{
    auto tv = std::make_shared<TV> ();
    auto radio = std::make_shared<Radio> ();
    RemoteControl remote1(tv);
    remote1.powerOn();

    AdvancedRemoteControl remote2(radio);
    remote2.powerOn();
    remote2.setVolume(20);
    remote2.mute();
    remote2.powerOff();
}
