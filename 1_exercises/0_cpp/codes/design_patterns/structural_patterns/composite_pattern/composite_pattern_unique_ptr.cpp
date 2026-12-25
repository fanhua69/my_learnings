// uuid: 03098a9e-8b07-4096-895f-74f238b750ca

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Component {
        public:
        virtual void show(int depth = 0) const = 0;
        virtual ~Component() = default;
    };

    class File: public Component {
        private:
        string name;
        public:
        explicit File(string name) : name(std::move(name)) {}

        void show(int depth = 0 ) const override {
            cout << string(depth * 2, ' ') << "File: " << name << '\n';
        }
    };

    class Directory : public Component {
        private:
        string name;
        vector<unique_ptr<Component>> children;

        public:
        explicit Directory(string name)
        : name(std::move(name))
        {}

        void add(unique_ptr<Component> child)
        {
            if(child)
                children.push_back(std::move(child));
        }

        void show(int depth = 0) const override {
            cout << string (depth * 2, ' ' )
            << "Directory : " << name << '\n';

            for (const auto &child : children)
            {
                child ->show(depth + 1);
            }
        }
    };

} // === compiling unit namespace end

void composite_pattern_unique_ptr_main()
{
    auto root = make_unique<Directory>("Root");
    root->add(make_unique<File>("a.txt"));
    root->add(make_unique<File>("b.txt"));

    auto documents = make_unique<Directory>("report.pdf");
    auto projects = make_unique<Directory>("Projects");
    projects->add(make_unique<File>("main.cpp"));
    documents->add(std::move(projects));
    root->add(std::move(documents));
    root->show();
}
