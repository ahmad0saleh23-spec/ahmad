import { CarouselSlider } from "@website/interactions/carousel/carousel_slider";
import { registry } from "@web/core/registry";

const quoteCarouselSelector =
    'section[data-name="Quotes"] .s_quotes_carousel, section[data-name="Quotes Minimal"] .s_quotes_carousel';
const CarouselSliderEdit = (I) =>
    class extends I {
        dynamicContent = {
            ...this.dynamicContent,
            _root: {
                ...this.dynamicContent._root,
                "t-on-content_changed": this.onContentChanged,
                "t-on-click": this.onClickInEditMode,
                "t-on-slide.bs.carousel": this.onSlideCarousel,
                "t-on-slid.bs.carousel": this.onSlidCarousel,
            },
        };
        // Pause carousel in edit mode.
        carouselOptions = { ride: false, pause: true, keyboard: false };
        showClickableSlideLinks = false;

        onContentChanged() {
            this.computeMaxHeight();
        }
        onClickInEditMode(event) {
            const carouselRootEl = event.target.closest(quoteCarouselSelector);
            // Skip handling if not a quotes carousel or if the click is
            // outside the carousel inner element
            if (!event.target.closest(".carousel-inner") || !carouselRootEl) {
                return;
            }
            this.carouselInnerEl
                .querySelector(".o-slide-focused")
                ?.classList.remove("o-slide-focused");
            const clickedSlide = event.target.closest(".carousel-slide");
            clickedSlide?.classList.add("o-slide-focused");
        }
        onSlideCarousel(ev) {
            if (this.carouselInnerEl.closest(quoteCarouselSelector)) {
                const focusedSlideEl = this.carouselInnerEl.querySelector(".o-slide-focused");
                focusedSlideEl.classList.remove("o-slide-focused");
            }
            super.onSlideCarousel(ev);
        }
        onSlidCarousel(event) {
            super.onSlidCarousel(event);
            if (this.carouselInnerEl.closest(quoteCarouselSelector)) {
                event.relatedTarget.classList.add("o-slide-focused");
            }
        }
    };

registry.category("public.interactions.edit").add("website.carousel_slider", {
    Interaction: CarouselSlider,
    mixin: CarouselSliderEdit,
});
