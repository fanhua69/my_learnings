// uuid: ccaca1eb-113a-4c25-9e3f-f23ea47ff803

#include "headers.h"

namespace // === compiling unit namespace start
{

    class Glyph
    {
        public:
        virtual ~Glyph () = default;
        virtual void draw(int row, int col, int fontsize) const = 0;
    };

    class CharacterGlyph final : public Glyph
    {
        public:
        CharacterGlyph (char ch, std::string fontFamily)
        : ch_(ch), fontFamily_(std::move(fontFamily)) {}

        void draw(int row, int col, int fontSize) const override {
            std::cout << "Glyph '" << ch_ << "' [" << fontFamily_ << "] "
            << "at (" << row <<", " << col << "), size = " << fontSize << '\n';
        }

        private:
        char ch_;
        std::string fontFamily_;
    };

    class GlyphFactory {
        public:
        std::shared_ptr<const Glyph> getGlyph(char ch, const std::string& fontFamily)
        {
            const std::string key = fontFamily + ":" + std::string(1,ch);
            auto it = pool_.find(key);
            if(it!=pool_.end())
            {
                if (auto existing = it->second.lock()) {
                    return existing;
                }
            }

            auto created = std::make_shared<CharacterGlyph>(ch, fontFamily);
            pool_[key] = created;
            return created;
        }

        std::size_t activeCount() const {
            std::size_t alive = 0;
            for(const auto & [ _, weakPtr] : pool_)
            {
                if(!weakPtr.expired()) {
                    ++alive;
                }
            }
            return alive;
        }

        std::unordered_map<std::string, std::weak_ptr<const Glyph>> pool_;
    };

} // === compiling unit namespace end

void fly_weight_pattern_glyph_main()
{
    GlyphFactory factory;
    auto g1 = factory.getGlyph('a', "Menlo");
    auto g2 = factory.getGlyph('b', "Menlo");
    auto g3 = factory.getGlyph('c', "Menlo");
    auto g4 = factory.getGlyph('a', "Fixedsys");
    g1->draw(1, 0, 14);
    g2->draw(1,1,14);
    g3->draw(1,2,14);
    g4->draw(1,3, 14);

    std::cout << "Same shared glyph for 'a'? " << (g1.get() == g2.get() ? "Yes" : "no")
    <<", active glyphs: " << factory.activeCount() << "\n";
}
