// uuid: 02a8ae05-a3c7-40cb-9c8d-70d3c530e928

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Logger {
        public:
        virtual void write ( const std::string &message) = 0;
        virtual ~Logger() = default;
    };

    class ConsoleLogger : public Logger {
        public:
            void write(const std::string &message) override
            {
                std::cout << message <<'\n';
            }
    };

    class LoggerDecorator : public Logger
    {
        protected:
        std::unique_ptr<Logger> logger_;
        public:
        explicit LoggerDecorator(std::unique_ptr<Logger> logger)
        : logger_(std::move(logger))
        {}
    };

    class TimestampDecorator: public LoggerDecorator {
        public:
        using LoggerDecorator::LoggerDecorator;

        void write(const std::string &message) override {
            logger_->write("[Time]" + message);
        }
    };

    class LevelDecorator : public LoggerDecorator {
        public:
        using LoggerDecorator::LoggerDecorator;
        void write(const std::string &message) override {
            logger_->write("[Level]" + message);
        }
    };

} // === compiling unit namespace end

void decorator_pattern_main()
{
    std::unique_ptr<Logger> logger =
    std::make_unique<TimestampDecorator> (
        std::make_unique<LevelDecorator> (
            std::make_unique<ConsoleLogger> ()
        )
    );

    auto cl = std::make_unique<ConsoleLogger> ();
    auto ll = std::make_unique<LevelDecorator> (std::move(cl));
    auto tl = std::make_unique<TimestampDecorator> (std::move(ll));
    tl->write(" timestamp, level, console");

    logger->write("Hello");
}
