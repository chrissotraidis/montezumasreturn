#import <UIKit/UIKit.h>
#include "mobile-framing.h"
#include "mobile-hud.h"

@interface MonteHudView : UIView
- (void)applySample:(MonteMobileHud)sample;
@end

namespace {
UIColor *ink() { return [UIColor colorWithRed:.96 green:.93 blue:.86 alpha:1]; }
UIColor *muted() { return [UIColor colorWithRed:.75 green:.72 blue:.65 alpha:1]; }

UILabel *caption(NSString *text) {
    UILabel *label = [UILabel new];
    label.font = [UIFont systemFontOfSize:9 weight:UIFontWeightSemibold];
    label.textColor = muted();
    label.text = text;
    return label;
}

UILabel *number() {
    UILabel *label = [UILabel new];
    label.font = [UIFont monospacedDigitSystemFontOfSize:14 weight:UIFontWeightSemibold];
    label.textColor = ink();
    label.adjustsFontSizeToFitWidth = YES;
    label.minimumScaleFactor = .7;
    return label;
}

float fraction(float value) {
    return std::isfinite(value) ? std::clamp(value, 0.f, 1.f) : 0.f;
}

void setText(UILabel *label, NSString *text) {
    if (![label.text isEqualToString:text])
        label.text = text;
}

MonteHudView *hud;
}

@implementation MonteHudView {
    UILabel *_healthTitle, *_airTitle;
    UIView *_healthTrack, *_airTrack, *_healthFill, *_airFill;
    NSArray<UILabel *> *_titles, *_numbers;
    float _health, _air;
    BOOL _timed;
    bool _sampled;
    MonteMobileHud _sample;
}

- (instancetype)initWithFrame:(CGRect)frame {
    if ((self = [super initWithFrame:frame])) {
        self.backgroundColor = [UIColor colorWithRed:.074 green:.071 blue:.066 alpha:.94];
        self.layer.cornerRadius = 12;
        self.layer.borderWidth = 1 / UIScreen.mainScreen.scale;
        self.layer.borderColor = [UIColor colorWithRed:.93 green:.80 blue:.61 alpha:.33].CGColor;
        self.userInteractionEnabled = NO;
        self.isAccessibilityElement = YES;
        self.accessibilityIdentifier = @"montezuma.hud";
        self.accessibilityLabel = @"Game status";
        _healthTitle = caption(@"HEALTH");
        _airTitle = caption(@"AIR");
        _healthTrack = [UIView new];
        _airTrack = [UIView new];
        _healthFill = [UIView new];
        _airFill = [UIView new];
        _healthFill.backgroundColor = [UIColor colorWithRed:.99 green:.64 blue:.37 alpha:1];
        _airFill.backgroundColor = [UIColor colorWithRed:.45 green:.81 blue:.85 alpha:1];
        for (UIView *track in @[_healthTrack, _airTrack]) {
            track.layer.cornerRadius = 2;
            track.clipsToBounds = YES;
            track.backgroundColor = [UIColor colorWithWhite:1 alpha:.14];
            [self addSubview:track];
        }
        [_healthTrack addSubview:_healthFill];
        [_airTrack addSubview:_airFill];
        [self addSubview:_healthTitle];
        [self addSubview:_airTitle];
        _titles = @[caption(@"TREASURE"), caption(@"SCORE"), caption(@"LIVES"), caption(@"TIME")];
        _numbers = @[number(), number(), number(), number()];
        for (UILabel *label in [_titles arrayByAddingObjectsFromArray:_numbers]) {
            label.textAlignment = NSTextAlignmentCenter;
            [self addSubview:label];
        }
    }
    return self;
}

- (void)applySample:(MonteMobileHud)sample {
    const float health = fraction(sample.health), air = fraction(sample.air);
    const BOOL timed = std::isfinite(sample.time_left) && sample.time_left >= 0;
    const int seconds = timed ? int(std::ceil(std::min(sample.time_left, 3599.f))) : 0;
    sample.health = health;
    sample.air = air;
    sample.time_left = timed ? seconds : -1;
    if (_sampled && sample.health == _sample.health && sample.air == _sample.air &&
        sample.time_left == _sample.time_left && sample.lives == _sample.lives &&
        sample.score == _sample.score && sample.treasure == _sample.treasure &&
        sample.treasure_total == _sample.treasure_total)
        return;
    _sampled = true;
    _sample = sample;
    NSString *treasure = sample.treasure_total ?
        [NSString stringWithFormat:@"%u/%u", sample.treasure, sample.treasure_total] :
        [NSString stringWithFormat:@"%u", sample.treasure];
    setText(_numbers[0], treasure);
    setText(_numbers[1], [NSString stringWithFormat:@"%u", sample.score]);
    setText(_numbers[2], [NSString stringWithFormat:@"%u", sample.lives]);
    NSString *time = [NSString stringWithFormat:@"%d:%02d", seconds / 60, seconds % 60];
    if (timed)
        setText(_numbers[3], time);
    NSString *status = [NSString stringWithFormat:
        @"Health %d percent, air %d percent, treasure %@, score %u, lives %u",
        int(std::lround(health * 100)), int(std::lround(air * 100)),
        treasure, sample.score, sample.lives];
    if (timed)
        status = [status stringByAppendingFormat:@", time remaining %@", time];
    if (![self.accessibilityValue isEqualToString:status])
        self.accessibilityValue = status;
    if (_health != health || _air != air || _timed != timed) {
        _health = health;
        _air = air;
        _timed = timed;
        [self setNeedsLayout];
    }
}

- (void)layoutSubviews {
    [super layoutSubviews];
    const CGFloat w = CGRectGetWidth(self.bounds);
    const CGFloat meter = std::min(w * .34, CGFloat(120));
    _healthTitle.frame = CGRectMake(11, 6, 38, 14);
    _airTitle.frame = CGRectMake(11, 20, 38, 14);
    const CGFloat track = std::max(CGFloat(0), meter - 54);
    _healthTrack.frame = CGRectMake(49, 11, track, 4);
    _airTrack.frame = CGRectMake(49, 25, track, 4);
    _healthFill.frame = CGRectMake(0, 0, track * _health, 4);
    _airFill.frame = CGRectMake(0, 0, track * _air, 4);
    const NSUInteger count = _timed ? 4 : 3;
    const CGFloat cell = (w - meter - 8) / count;
    for (NSUInteger i = 0; i < 4; ++i) {
        _titles[i].hidden = _numbers[i].hidden = i >= count;
        _titles[i].frame = CGRectMake(meter + cell * i, 5, cell, 12);
        _numbers[i].frame = CGRectMake(meter + cell * i, 17, cell, 17);
    }
}
@end

void montezuma_mobile_hud_update(UIView *parent, bool visible) {
    if (!parent || !visible) {
        hud.hidden = YES;
        return;
    }
    if (!hud)
        hud = [MonteHudView new];
    if (hud.superview != parent)
        [parent addSubview:hud];
    const CGFloat w = CGRectGetWidth(parent.bounds), h = CGRectGetHeight(parent.bounds);
    const UIEdgeInsets safe = parent.safeAreaInsets;
    const bool portrait = h > w;
    const CGFloat width = std::min(w - safe.left - safe.right - 24, CGFloat(440));
    const CGFloat top = portrait ?
        (montezuma_mobile::portrait_header(int(w)) - 40) / 2.0 : 12;
    const CGRect frame = CGRectMake(safe.left + (w - safe.left - safe.right - width) / 2,
                                    safe.top + std::max(CGFloat(0), top), width, 40);
    if (!CGRectEqualToRect(frame, hud.frame))
        hud.frame = frame;
    [hud applySample:montezuma_mobile_hud_snapshot()];
    hud.hidden = NO;
}

void montezuma_mobile_hud_remove() {
    [hud removeFromSuperview];
    hud = nil;
}
